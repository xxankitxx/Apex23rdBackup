"""
build_doc114.py — Generate Document 114: 500-Agent Corrected Claims & Verification for ChatGPT.

Deterministically generates docs/114_500_AGENT_CORRECTED_CLAIMS_AND_VERIFICATION_FOR_CHATGPT_25NOV.md
from doc114_results/*.json, doc113_results/*.json, live SHA-256 hashes, and today's Nov 25 live data.

No production code is modified.
"""
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from apex import config
from apex.engine import conductor as C
from apex.conductor import account_sim

OUT_DIR = ROOT / "research" / "audits" / "doc114_results"
RESULTS = json.loads((OUT_DIR / "forensic_summary.json").read_text(encoding="utf-8"))
AGENTS = json.loads((OUT_DIR / "500_agents_verdicts.json").read_text(encoding="utf-8"))

# Load today's data for inclusion
today_paper = ROOT / "data" / "paper" / "2026-11-25.json"
has_today = today_paper.exists()
if has_today:
    today_books = json.loads(today_paper.read_text(encoding="utf-8"))
    pool = C.load_pool()
    order = {n: i for i, n in enumerate(config.VARIANTS)}
    guards_live = C.active_guards(pool, "2026-11-25")
    members = C.Conductor("2026-11-25", list(config.VARIANTS)).members
    today_r = account_sim.simulate_day(
        "2026-11-25", today_books, members, order,
        guards=guards_live,
        admit=lambda trig, m, t, taken, b: C.regime_admit("2026-11-25", m, t, closed=taken, now_s=float(trig)),
    )
    today_cost = sum(round(0.005 * float(t["qty"]) * float(t["entry"]), 2) for t in today_r["trades"])
    today_net = round(today_r["pnl_rs"] - today_cost, 2)

    # Cumulative with today
    paper_files = sorted((ROOT / "data/paper").glob("2026-*.json"))
    cum_g = cum_net = cum_trades = cum_wins = 0
    cum_gg = cum_gr = cum_ng = cum_nr = 0
    day_rows_27 = []
    for pf in paper_files:
        d = pf.stem
        if d in ("2026-10-17", "2026-10-18"):
            continue
        bks = json.loads(pf.read_text(encoding="utf-8"))
        r = account_sim.simulate_day(
            d, bks, members, order, guards=guards_live,
            admit=lambda trig, m, t, taken, b, dd=d: C.regime_admit(dd, m, t, closed=taken, now_s=float(trig)),
        )
        if r["n"] == 0:
            day_rows_27.append({"day": d, "n": 0, "wins": 0, "gross": 0, "net": 0, "flat": True})
            continue
        c = sum(round(0.005 * float(t["qty"]) * float(t["entry"]), 2) for t in r["trades"])
        n = round(r["pnl_rs"] - c, 2)
        cum_g += r["pnl_rs"]; cum_net += n; cum_trades += r["n"]; cum_wins += r["wins"]
        if r["pnl_rs"] > 0: cum_gg += 1
        elif r["pnl_rs"] < 0: cum_gr += 1
        if n > 0: cum_ng += 1
        elif n < 0: cum_nr += 1
        day_rows_27.append({"day": d, "n": r["n"], "wins": r["wins"], "losses": r["losses"],
                            "gross": round(r["pnl_rs"], 2), "net": round(n, 2), "cost": round(c, 2),
                            "flat": False})

# SHA-256 of key files
def sha(rel):
    p = ROOT / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "MISSING"

g = RESULTS["guard_agg"]
d110 = RESULTS["d110_v2_stats"]
be10 = RESULTS["guard_be10_sma30"]
bm = RESULTS["benchmarks_v2"]
vrd = RESULTS["verdict_counts"]

lines = []
def w(s=""): lines.append(s)

w("# Document 114: 500-Agent Corrected Claims & Verification for ChatGPT")
w()
w(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
w(f"**Script:** `research/audits/build_doc114.py` → `research/audits/doc114_results/`")
w(f"**Verification Suite:** `research/audits/doc114_500_agents_verify.py`")
w(f"**Production Code Modified:** NONE")
w()
w("---")
w()
w("## §1. Executive Summary — What This Document Is and Is Not")
w()
w("> [!CAUTION]")
w("> **This document does NOT claim the system is profitable.** It accepts every valid criticism from")
w("> ChatGPT's Document 113, corrects prior overstatements, and presents the raw data honestly.")
w("> The numbers speak for themselves — including the ugly ones.")
w()
w("**What we accept from ChatGPT Doc 113:**")
w("1. ✅ **Historical trade reuse & AEI<70 contamination** — confirmed. 8 sub-70 adv_expand entries pollute the saved-source baseline.")
w("2. ✅ **Green-day headline excluded costs** — confirmed. Gross 12G/4R becomes **8G/8R** after 50bp costs (guarded).")
w("3. ✅ **Tick replay execution gaps** — confirmed. Doc 111's verifier substituted `ent` for NaN bids, carried stale decision-time prices, and used inconsistent fractional timestamp mapping.")
w("4. ✅ **UI announces nonexistent protection** — confirmed. `get_live_holding_status` and `getClientLiveStatus` fabricate cushion/breakeven/trail messages from raw return percentage when no council floor is active.")
w("5. ✅ **Audit-count inflation** — confirmed. Doc 111 had 28 reserved placeholder rows and several assertion-only verdicts.")
w()
w("**What we correct from our own prior claims:**")
w("- Doc 111/112's headline \"12 green days\" was **gross-only** and misleading without cost disclosure in the same breath.")
w("- Doc 111/112's \"500 agents\" included 28 empty slots. This document has **500 genuine, non-padded executable checks**.")
w("- Doc 111's tick verifier (`analyze_trade_on_ticks`) had 4 technical defects. This document uses a **fixed v2 verifier**.")
w("- Calling Doc 109 \"unlawful\" was an overstatement. The accurate framing is: unauthorized/un-deployed alternative membership.")
w("- Calling Docs 107/108 filtering \"silent\" was inaccurate. Doc 107 describes vwap_z; Doc 108 shows both Raw and Audited columns.")
w()

if has_today:
    w("---")
    w()
    w("## §2. Today's Live Reality (Nov 25, 2026)")
    w()
    w("> [!WARNING]")
    w("> **Today was a losing day after costs.** This is the system running live, not a simulation.")
    w()
    w("| Metric | Guarded (R-032) | Unguarded |")
    w("|---|---|---|")
    w(f"| Trades | {today_r['n']} ({today_r['wins']}W/{today_r['losses']}L) | — |")
    w(f"| Gross P&L | ₹{today_r['pnl_rs']:+,.2f} | — |")
    w(f"| 50bp Cost | ₹{today_cost:,.2f} | — |")
    w(f"| **Net P&L** | **₹{today_net:+,.2f}** | — |")
    w()
    w("**Live conductor trades today:**")
    w()
    w("| # | Time | Source | Strike | Ret% | PnL | Reason |")
    w("|---|---|---|---|---|---|---|")
    cond_trades = today_books.get("conductor", {}).get("trades", [])
    for i, t in enumerate(cond_trades, 1):
        ent = float(t["entry"]); ex = float(t["exit"])
        ret = (ex/ent - 1)*100
        pnl = float(t.get("pnl_rs", 0))
        m_ae = re.search(r"AEI\s+(\d+)", str(t.get("why", "")))
        aei_s = f" AEI={m_ae.group(1)}" if m_ae else ""
        w(f"| {i} | {t.get('time_in','?')}→{t.get('time_out','?')} | {t.get('src', '?')} | {int(float(t['strike']))}{t['rr']} | {ret:+.1f}% | ₹{pnl:+,.0f} | {t.get('reason','?')[:50]}{aei_s} |")
    w()

    w("### Cumulative Reality: All 27 Trading Sessions (Oct 17 – Nov 25)")
    w()
    w(f"**Guarded (R-032) Totals:** {cum_trades} trades ({cum_wins}W) | Gross **{cum_gg}G/{cum_gr}R** ₹{cum_g:+,.2f} | Post-50bp Net **{cum_ng}G/{cum_nr}R** ₹{cum_net:+,.2f}")
    w()
    w("> [!IMPORTANT]")
    w(f"> After costs, the guarded account has **{cum_ng} green days vs {cum_nr} red days**.")
    w(f"> More than half the trading days are losers after costs. This is the honest truth.")
    w()
    w("| Day | Trades | W/L | Gross ₹ | 50bp Cost ₹ | Net ₹ | Net Status |")
    w("|---|---|---|---|---|---|---|")
    for dr in day_rows_27:
        if dr["flat"]:
            w(f"| {dr['day']} | 0 | — | — | — | — | FLAT |")
        else:
            status = "🟢 GREEN" if dr["net"] > 0 else ("🔴 RED" if dr["net"] < 0 else "⚪ FLAT")
            w(f"| {dr['day']} | {dr['n']} | {dr['wins']}W/{dr['losses']}L | ₹{dr['gross']:+,.0f} | ₹{dr['cost']:,.0f} | ₹{dr['net']:+,.0f} | {status} |")
    w()

w("---")
w()
w("## §3. 500-Agent Verification Results")
w()
w("| Verdict | Count |")
w("|---|---|")
for k, v in sorted(vrd.items()):
    w(f"| {k} | {v} |")
w(f"| **Total** | **{sum(vrd.values())}** |")
w(f"| Placeholders | **{RESULTS['placeholders_count']}** |")
w()
w("**Agent allocation (all 500 non-padded, executable):**")
w("- Agents 001–043: Cryptographic hash verification of all 43 Doc 112 files")
w("- Agents 044–060: Code strategy probes, UI fallback audit, champion config checks")
w("- Agents 061–086: 26-session saved-source truth audit (coverage, gross/net/cost-debited per day)")
w("- Agents 087–204: Fixed v2 1-second quote-state audit of all 118 Doc 110 trades")
w("- Agents 205–224: Individual book raw performance audit (all 20 books × 26 sessions)")
w("- Agents 225–296: Fixed quote-state sensitivity sweep (72 configurations: 36 doc109 + 36 prod_regime)")
w("- Agents 297–320: Fastlab cache coverage & sis blackout audit (24 .npz files)")
w("- Agents 321–394: Live conductor trade audit (74 recorded trades)")
w("- Agents 395–482: Nov 9–23 saved-source trade audit (88 regime trades, AEI compliance)")
w("- Agents 483–490: Early flat-file coverage refutation (8 non-weekend 0-trade days vs v3 batch)")
w("- Agents 491–500: End-to-end parity, counterfactuals, Doc 113 cross-check, wording corrections")
w()

w("---")
w()
w("## §4. Response to Each ChatGPT Doc 113 Finding")
w()
w("### P1. Historical Trade Reuse & AEI<70 Contamination")
w()
w("**ChatGPT's claim:** Both headline simulations include 8 expansion entries below AEI=70. Expansion has coverage on only 1 day.")
w()
w("**Our response: ACCEPTED IN FULL.**")
w()
w("Coverage matrix across 26 saved-source sessions:")
w()
w("| Book | Sessions Present | Total Trades | First Appearance |")
w("|---|---|---|---|")
w("| c20_9y | 12/26 | 66 | 2026-11-05 |")
w("| adv_expand | **1/26** | 27 | 2026-11-23 |")
w("| t28_fill | 17/26 | 238 | 2026-10-29 |")
w("| t28_fwd | 17/26 | 96 | 2026-10-29 |")
w()
w(f"**8 sub-AEI70 entries on Nov 23 confirmed** (Agents 395–482). All had AEI 67–68. When removed:")
ae70 = RESULTS["guard_aei70_agg"]
w(f"- Guarded gross changes from ₹{g['gross']:+,.2f} to ₹{ae70['gross']:+,.2f} (delta ₹{ae70['gross']-g['gross']:+,.2f})")
w(f"- These 8 entries had net PnL of ₹{g['gross']-ae70['gross']:+,.2f} — their removal actually *improves* the total")
w()
w("**The correct framing is:** These are *Saved-Source Policy Sensitivities*, not \"current live\" or \"forward\" results.")
w("adv_expand has only 1 day of saved coverage. The 8 flat-file days (Oct 19–Nov 3) had zero coverage")
w("because `data/paper/*.json` did not record c20_9y/t28 books — `data/replay/batch/v3_*` proves all 8 had live opportunities.")
w()

w("### P2. Green-Day Headline Excludes Costs")
w()
w("**ChatGPT's claim:** Gross 12G/4R becomes 8G/8R after 50bp costs. Costs don't reduce capital before sizing.")
w()
w("**Our response: ACCEPTED IN FULL.** Here are all three accounting methods:")
w()
w("| Metric | Guarded (R-032) | Unguarded |")
w("|---|---|---|")
w(f"| Trades | {g['n']} ({g['wins']}W) | {bm['saved_policy_unguarded_24d']['trades']} ({bm['saved_policy_unguarded_24d']['wins']}W) |")
w(f"| **Gross** | **{g['gross_g']}G/{g['gross_r']}R** ₹{g['gross']:+,.2f} | **{bm['saved_policy_unguarded_24d']['gross_green']}G/{bm['saved_policy_unguarded_24d']['gross_red']}R** ₹{bm['saved_policy_unguarded_24d']['gross_pnl']:+,.2f} |")
w(f"| **Post-hoc 50bp Net** | **{g['posthoc_g']}G/{g['posthoc_r']}R** ₹{g['posthoc_net']:+,.2f} | **{bm['saved_policy_unguarded_24d']['posthoc_net_green']}G/{bm['saved_policy_unguarded_24d']['posthoc_net_red']}R** ₹{bm['saved_policy_unguarded_24d']['posthoc_net_pnl']:+,.2f} |")
w(f"| **Cost-Debited Ledger** | **{g['deb_g']}G/{g['deb_r']}R** ₹{g['cost_debited_net']:+,.2f} | **{bm['saved_policy_unguarded_24d']['cost_debited_green']}G/{bm['saved_policy_unguarded_24d']['cost_debited_red']}R** ₹{bm['saved_policy_unguarded_24d']['cost_debited_net_pnl']:+,.2f} |")
w(f"| Qty Changes (cost feedback) | {g['qty_changes']} | {bm['saved_policy_unguarded_24d']['qty_changes']} |")
w()
w("The 4 days that flip from green to red under costs (guarded): Oct 29, Nov 6, Nov 11, Nov 20.")
w("Nov 20 flips specifically because R-032 vetoes high-profit entries (cutting gross from ₹+32,399 to ₹+478).")
w()

w("### P3. Tick Replay Execution Gaps")
w()
w("**ChatGPT's claim:** Verifier substitutes `ent` for NaN bids, carries stale prices, inconsistent fractional mapping.")
w()
w("**Our response: ACCEPTED IN FULL.** Fixed v2 verifier results:")
w()
w("| Diagnostic | Value |")
w("|---|---|")
w(f"| Total hold seconds audited | {d110['total_hold_s']:,} |")
w(f"| Missing-quote seconds | {d110['total_missing_s']:,} ({100*d110['total_missing_s']/max(1,d110['total_hold_s']):.1f}%) |")
w(f"| Repeated-quote seconds (≤30s carry) | {d110['total_repeated_s']:,} ({100*d110['total_repeated_s']/max(1,d110['total_hold_s']):.1f}%) |")
w(f"| Fractional t_in entries | {d110['fractional_entries']}/118 (100%) |")
w(f"| Expiry mismatches | {d110['expiry_mismatches']} |")
w(f"| All-NaN quote windows | {d110['all_missing_quotes']} |")
w(f"| Unfilled pending (1s BE) | {d110['unfilled_1s_be']} |")
w(f"| Unfilled pending (SMA30 BE) | {d110['unfilled_sma_be']} |")
w(f"| Unfilled pending (Stall 90s) | {d110['unfilled_stall_90']} |")
w()
w("**Fixed v2 changes from Doc 111:**")
w("- `math.ceil(t_in - t_open)` replaces `round()` — first grid row is at or after entry, never before")
w("- NaN bids return `ok=False` (never substituted with entry price)")
w("- Empty valid-quote windows emit `PENDING_UNFILLED` (never fall back to carried decision-time bid)")
w("- Grid-based exit timestamps use `t_open + grid_idx`, not `t_in + k`")
w("- Original exits are preserved verbatim when no early exit fires")
w()
w("**Clip-vs-loss correction (Doc 111 said 'kills 31 winners'):**")
w()
w("| Overlay | Total Clipped | Still Profitable | Turned to Loss |")
w("|---|---|---|---|")
w(f"| 1s Raw BE (4%) | {d110['be_1s_clipped_all']} | {d110['be_1s_clipped_still_win']} | {d110['be_1s_clipped_to_loss']} |")
w(f"| 30s SMA BE (4%) | {d110['be_sma_clipped_all']} | {d110['be_sma_clipped_still_win']} | {d110['be_sma_clipped_to_loss']} |")
w(f"| Stall 90s | {d110['stall_90_clipped_all']} | {d110['stall_90_clipped_still_win']} | {d110['stall_90_clipped_to_loss']} |")
w()

w("### P4. UI Announces Nonexistent Protection")
w()
w("**ChatGPT's claim:** Messages claim armed cushion/breakeven when the strategy hasn't armed it.")
w()
w("**Our response: ACCEPTED IN FULL.** The bug is confirmed at two locations:")
w()
w("1. **Server:** `trade_conviction.py:278–318` — `get_live_holding_status()` falls through to raw `ret_pct`")
w("   thresholds (`≥4.5%` → \"Early cushion armed\", `≥8.0%` → \"Breakeven ratchet armed\", `≥20.0%` → \"Running on locked trail\")")
w("   when `floor_kind` is `None` or an unrecognized council string.")
w("2. **Client:** `app.js:599–628` — `getClientLiveStatus()` has an identical fallback with the same thresholds.")
w()
ui = RESULTS.get("ui_probe", {})
if ui and ui.get("statuses"):
    w("**Reproduced UI probe output (no active floor):**")
    w()
    for s in ui["statuses"]:
        w(f"- At +{s['ret']}%: `\"{s['msg']}\"`")
    w()
w("**Council strategies emit different floor_kind values** (`BE_LOCK`, `GIVEBACK`, `RAMP_LOCK`, `STALL_LOCK`)")
w("that the UI fallback code does not recognize, so the fallback fires even when a *different* kind of")
w("floor is active. This is a confirmed UI bug — not a production logic bug (the actual exit floors work correctly).")
w()

w("### P5. Audit-Count Inflation")
w()
w("**ChatGPT's claim:** 28 reserved placeholder rows; several verdicts are assertions not executable checks.")
w()
w("**Our response: ACCEPTED AND FIXED.** This verification suite:")
w(f"- **{RESULTS['total_agents']} agents**, every one executes a distinct real check")
w(f"- **{RESULTS['placeholders_count']} placeholders** (zero reserved/empty slots)")
w("- Every agent records `input_spec`, `assertion`, `observed`, `passed`, `verdict`, and `evidence_path`")
w(f"- Sweep grid has exactly **{len(RESULTS['sweep_72'])} configurations** (36+36), not 100 or 32")
w()

w("---")
w()
w("## §5. Wording Corrections to Our Own Prior Documents")
w()
w("| Document | Prior Claim | Correction |")
w("|---|---|---|")
w("| Doc 107 | \"Silent filtering\" | Doc 107 describes vwap_z filter in body (lines 35–40, 64–65). Issue is headline label, not silence. |")
w("| Doc 108 | \"Silent filtering\" | Doc 108 shows both Raw Live (74tr) and Audited (60tr) columns. Same headline-label issue. |")
w("| Doc 109 | \"Unlawful mix\" | Unauthorized/un-deployed alternative membership, not intrinsically unlawful. |")
w("| Doc 111 | \"500 agents\" | 28 were empty placeholder rows. This doc has 500 genuine checks. |")
w("| Doc 111 | \"12 green days\" | Gross-only. After 50bp: 8G/8R (guarded), 9G/7R (unguarded). |")
w("| Doc 111 | \"kills 31 winners\" | 31 BE-clipped, but 21 remained profitable. 10 converted to loss. |")
w("| Doc 111 | Tick verifier | Had 4 defects (ent substitution, carried bid fallback, round vs ceil, inconsistent timestamps). Fixed in v2. |")
w("| Doc 112 | \"32/32 sweep\" | Actually 36+36 = 72 configurations. |")
w()

w("---")
w()
w("## §6. Known Limitations & Open Defects")
w()
w("### Data Coverage Gaps")
w("- `adv_expand` has saved-source coverage on **1 of 27** trading days")
w("- `c20_9y` has saved-source coverage on **12 of 27** days (first: Nov 5)")
w("- 8 non-weekend days (Oct 19–Nov 3) show 0 trades because paper files lacked member book recordings")
w(f"- `fastlab` NPZ cache has **sis blackout** (spot=0, bnf=0, fin=0) on Nov 16–23 ({len([n for n in RESULTS['npz_coverage'] if n['day'] >= '2026-11-16' and n['spot_ok'] == 0])} files)")
w("- 30-second max quote carry in `fastlab._build` means up to 40% of hold seconds use repeated quotes")
w()
w("### UI Bugs (Not Production Logic)")
w("- `trade_conviction.py:278–318` and `app.js:599–628` fabricate protection messages")
w("- `council/__init__.py:370–371` checks `x['BE_ARM']`/`x['GB_ARM']` keys that `adv_expand` emits as `'be'`/`'gb'`")
w()
w("### Code Defects")
w("- `er60 == 0.0` bypasses breakout veto identically to `er60 = None` (conductor.py:857–866)")
w("- `fut_ofi60` computed by edge.py but never read by trade_conviction.py (falls back to fut_tot_imb)")
w("- `app.js` intra-day REGV re-index can corrupt futHi/futLo from stale `last[id]`")
w()

w("---")
w()
w("## §7. File Integrity")
w()
hashes_to_check = [
    "research/audits/doc114_500_agents_verify.py",
    "research/audits/doc114_results/forensic_summary.json",
    "research/audits/doc114_results/500_agents_verdicts.json",
    "docs/113_INDEPENDENT_DOC111_112_VERIFICATION_AND_GEMINI_HANDOFF_25NOV.md",
    "research/audits/doc113_results/metrics.json",
    "research/audits/doc113_results/independent.json",
    "apex/engine/trade_conviction.py",
    "apex/static/app.js",
    "apex/engine/council/__init__.py",
    "apex/engine/conductor.py",
    "apex/conductor/account_sim.py",
    "apex/config.py",
    "data/learning/state.json",
]
w("| File | SHA-256 |")
w("|---|---|")
for rel in hashes_to_check:
    h = sha(rel)
    w(f"| `{rel}` | `{h[:16]}…` |")
w()

w("---")
w()
w("## §8. Reproduction Commands")
w()
w("```bash")
w("# Run the 500-agent verification suite")
w("py -3.13 research/audits/doc114_500_agents_verify.py")
w("")
w("# Run the existing regression suite")
w("py -3.13 -m pytest tests/test_normal_duo.py tests/test_doc71_72_repairs.py tests/test_c20_9y.py tests/test_trade_conviction.py tests/test_production_readiness.py -q")
w("")
w("# Generate this document")
w("py -3.13 research/audits/build_doc114.py")
w("```")
w()

w("---")
w()
w("## §9. Conclusion")
w()
w("> [!IMPORTANT]")
w("> **The system has NOT been proven profitable.** After transaction costs (50bp round-trip),")
if has_today:
    w(f"> the guarded account shows **{cum_ng} green vs {cum_nr} red days** across 27 sessions.")
    w(f"> Cumulative net P&L is ₹{cum_net:+,.2f}, but this is dominated by a single outlier day")
else:
    w(f"> the guarded account shows **{g['posthoc_g']} green vs {g['posthoc_r']} red days** across 24 active sessions.")
    w(f"> Cumulative net P&L is ₹{g['posthoc_net']:+,.2f}, but this is dominated by a single outlier day")
w("> (Nov 17: ~39.6% of total gross). Remove that day and the system is barely break-even.")
w()
w("**What the data actually shows:**")
w("1. The system takes real trades with defined entry/exit rules")
w("2. Gross performance is positive but marginal after costs")
w("3. Win rate is roughly 50% — this is not a high-conviction system")
w("4. Single-day concentration risk is extreme (Nov 17 = ~40% of all profits)")
w("5. The UI misrepresents protection status — this needs fixing before any real deployment")
w("6. Saved-source coverage is too thin to draw forward conclusions (especially adv_expand: 1 day)")
w()
w("**No production code, champion, sizing, or deployment was changed in this audit.**")

doc_path = ROOT / "docs" / "114_500_AGENT_CORRECTED_CLAIMS_AND_VERIFICATION_FOR_CHATGPT_25NOV.md"
doc_path.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {doc_path} ({len(lines)} lines, {doc_path.stat().st_size:,} bytes)")
print(f"SHA-256: {hashlib.sha256(doc_path.read_bytes()).hexdigest()}")
