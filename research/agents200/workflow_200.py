import asyncio
import json
import pathlib
from datetime import datetime, timezone, timedelta

ROOT = pathlib.Path(WORKSPACES[0]) if WORKSPACES else pathlib.Path(r"D:\ApexOptions")
BASE = ROOT / "research" / "agents200"
REPORTS = BASE / "reports"
INDEX_PATH = BASE / "reports_index.jsonl"
FAILED_PATH = BASE / "failed_ids.json"
IST = timezone(timedelta(hours=5, minutes=30))

REPORT_SCHEMA = {
    "type": "object",
    "required": [
        "agent_id",
        "target",
        "verdict",
        "confidence",
        "core_diagnosis",
        "top_3_improvements",
        "peak_to_loss_finding",
        "overfitting_risk",
        "clone_or_dependency_note",
        "pre_registered_test",
        "full_report_markdown",
    ],
    "properties": {
        "agent_id": {"type": "integer"},
        "target": {"type": "string"},
        "verdict": {
            "type": "string",
            "enum": [
                "KEEP_UNTOUCHED",
                "IMPROVE_TEST",
                "TRACK_ONLY",
                "FIX_BUG_FIRST",
                "RETIRE_CANDIDATE",
                "SYSTEM_CHANGE",
            ],
        },
        "confidence": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"]},
        "core_diagnosis": {"type": "string"},
        "top_3_improvements": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 1,
            "maxItems": 5,
        },
        "peak_to_loss_finding": {"type": "string"},
        "overfitting_risk": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"]},
        "clone_or_dependency_note": {"type": "string"},
        "pre_registered_test": {"type": "string"},
        "full_report_markdown": {"type": "string"},
    },
}


def build_prompt(entry: dict, dossier_text: str) -> str:
    aid = entry["agent_id"]
    target = entry["target"]
    kind = entry["kind"]
    code_hint = entry.get("code_hint") or "none"

    special_instructions = ""
    if kind == "original_book":
        special_instructions = (
            "Cover ALL 9 required sections in `full_report_markdown`:\n"
            "1. Executive Verdict & Key Metrics Table\n"
            "2. Exact Mechanics, Role & Hypothesis Tested (cite specific code/mechanics from dossier)\n"
            "3. 45-Day Replay Stability (All 45d vs Early 22d vs Later 23d vs 21-24 Dec vs Strict whole-day; ex-best-2; max DD; fees & slippage)\n"
            "4. Trade-Level Forensics (exit reasons, regimes, CE vs PE, monthly drift, IST time-of-day, hold duration, top 5 winners/losers)\n"
            "5. December Live Paper Record & Peak-to-Loss Reversal Autopsy (why positive peaks became losses, or note if none/no Dec trades)\n"
            "6. Audit of Isolated Rule Tests (T/R/D/etc. — did any rule improve both early & later halves without destroying >=20% runners or relying on touch fills?)\n"
            "7. Controls, Correlation, Clone Overlap & Overfitting Risk (compare vs conductor/futures_only/random_entry; cite exact Jaccard overlap)\n"
            "8. Ranked Concrete Improvement Proposals (at least 3 specific, falsifiable changes tailored to THIS book's failure modes — include exact mechanism, expected mechanism of benefit, runner-destruction risk, and execution/fee realism)\n"
            "9. Final Recommendation (`KEEP_UNTOUCHED` / `IMPROVE_TEST` / `TRACK_ONLY` / `FIX_BUG_FIRST` / `RETIRE_CANDIDATE`) & Pre-Registered Out-of-Sample Acceptance Bar (sample size, metric, kill criteria)."
        )
    elif kind == "shadow24_variant":
        special_instructions = (
            "Cover ALL 8 required sections in `full_report_markdown`:\n"
            "1. Executive Verdict: Did this isolated variant help or hurt on 28 Dec AND historically?\n"
            "2. Exact Variant Rule Mechanics (T/R/D logic) & Potential Blind Spots\n"
            "3. 2026-12-28 Live Paired Result (native vs variant, delta, fees, touch legs, forecast_exit_gaps validity)\n"
            "4. Window-by-Window Attribution (common vs original-only skipped vs variant-only replacement trades; capital/lot-size effects)\n"
            "5. Proposal Decision Audit (veto vs unknown vs allow counts; analyze exact vetoed/unknown timestamps, futures/quotes/regimes)\n"
            "6. Historical Doc 210 Reality Check (early vs later net, hindsight selection, wins skipped, loss-rate distortion, overlap)\n"
            "7. Concrete Improvements to This Rule / Instrumentation (how to fix unknowns, forecast gaps, replacement-trade damage, or runner kills)\n"
            "8. Final Recommendation (`KEEP_UNTOUCHED` / `IMPROVE_TEST` / `TRACK_ONLY` / `FIX_BUG_FIRST` / `RETIRE_CANDIDATE`) & Exact Prospective Test Bar."
        )
    else:
        special_instructions = (
            "You are a dedicated standalone/retired/cross-cutting forensic specialist. "
            "Inspect ONLY the relevant source files listed in your dossier (read-only) if needed to verify exact lines, "
            "then produce a deep, rigorous, 1,000-1,800 word technical report in `full_report_markdown` with:\n"
            "1. Executive Verdict\n"
            "2. Exact Evidence & Verified Code Findings (file:line citations whenever verified)\n"
            "3. Root-Cause Diagnosis of Failure Modes\n"
            "4. Quantitative / Risk Impact Analysis\n"
            "5. Concrete Ranked Improvement Blueprint (minimal, safe, falsifiable changes)\n"
            "6. What NOT To Do (anti-patterns / hindsight traps / runner-destroying fixes)\n"
            "7. Day-by-Day Evolution & Pre-Registered Acceptance Criteria."
        )

    return f"""You are **Independent Research Agent #{aid:03d} of 200** assigned exclusively to: **`{target}`** (`{kind}`).

STRICT ISOLATION RULES (MANDATORY):
- You work strictly INDIVIDUALLY. Do NOT read any file in `research/agents200/reports/`, `research/agents200/panel/`, `research/agents200/reports_index.jsonl`, or any other agent's dossier.
- Do NOT edit, create, or delete any file, and do NOT run commands that alter state.
- You already have your COMPLETE pre-computed factual dossier below. Rely on its exact numbers — NEVER invent, round dishonestly, or extrapolate unverified figures.
- You may optionally call `read_file` on at most 1 targeted slice (≤120 lines) of `{code_hint}` ONLY if helpful to verify exact mechanics of `{target}` (never read full multi-thousand-line files and never wander into other agents' folders).
- Be brutally honest, uncompromising, and quantitative. Distinguish hindsight/in-sample from out-of-sample evidence, gross rule prices from funded after-fee whole-lot fills, `touch` estimates from `sweep` depth, and genuine edge from clones or luck. Flag any arbitrary time-of-day wall or regime-cherry-picking as high-overfit risk (note owner prefers mechanical/structural fixes over arbitrary clock cutoffs).

{special_instructions}

Return your result strictly via the `finish` tool matching the JSON schema. Aim for ~900-1,500 words of dense, specific, evidence-backed analysis in `full_report_markdown` (Markdown tables, exact ₹ and % figures, zero filler).

=== YOUR EXCLUSIVE FACTUAL DOSSIER (`{entry['dossier']}`) ===
{dossier_text}
=== END DOSSIER ==="""


def append_index(record: dict):
    with INDEX_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_completed_ids() -> set:
    done = set()
    if INDEX_PATH.exists():
        for ln in INDEX_PATH.read_text(encoding="utf-8", errors="replace").splitlines():
            if ln.strip():
                try:
                    rec = json.loads(ln)
                    rp = ROOT / rec["report_path"]
                    if rp.exists() and rp.stat().st_size > 400:
                        done.add(int(rec["agent_id"]))
                except Exception:
                    pass
    return done


async def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))

    ids_filter = args.get("ids") if isinstance(args, dict) else None
    start_id = int(args.get("start", 1)) if isinstance(args, dict) else 1
    end_id = int(args.get("end", 200)) if isinstance(args, dict) else 200
    wave_size = int(args.get("wave_size", 10)) if isinstance(args, dict) else 10
    model_name = args.get("model", "flash") if isinstance(args, dict) else "flash"
    type_name = args.get("type_name", "research") if isinstance(args, dict) else "research"
    force = bool(args.get("force", False)) if isinstance(args, dict) else False

    done_ids = set() if force else load_completed_ids()
    selected = []
    for entry in manifest:
        aid = entry["agent_id"]
        if ids_filter is not None and aid not in ids_filter:
            continue
        if ids_filter is None and not (start_id <= aid <= end_id):
            continue
        if aid in done_ids:
            continue
        selected.append(entry)

    log(f"Selected {len(selected)} agents (already done: {len(done_ids)}, model={model_name}, type={type_name}, wave_size={wave_size})")
    if not selected:
        return {"status": "nothing_to_do", "done_count": len(done_ids)}

    failures = []
    completed_now = 0

    async def run_one(entry: dict):
        nonlocal completed_now
        aid = entry["agent_id"]
        dossier_path = ROOT / entry["dossier"]
        dossier_text = dossier_path.read_text(encoding="utf-8")
        # Cap absurdly long dossiers safely just in case
        if len(dossier_text) > 32000:
            dossier_text = dossier_text[:32000] + "\n\n[dossier truncated at 32k chars]\n"
        prompt = build_prompt(entry, dossier_text)
        role = f"Agent {aid:03d} · {entry['target'][:24]}"
        last_err = None
        for attempt in (1, 2):
            try:
                res = await agent(
                    prompt=prompt if attempt == 1 else (prompt + f"\n\n[Retry {attempt}: ensure you call finish with complete valid JSON matching schema.]"),
                    schema=REPORT_SCHEMA,
                    role=role,
                    type_name=type_name,
                    workspace="inherit",
                    model=model_name,
                )
                rpath = ROOT / entry["report"]
                rpath.parent.mkdir(parents=True, exist_ok=True)
                now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")
                header = (
                    f"<!-- Agent {aid:03d} | target={entry['target']} | kind={entry['kind']} | "
                    f"cluster={entry['cluster']} | verdict={res['verdict']} | "
                    f"confidence={res['confidence']} | overfitting={res['overfitting_risk']} | "
                    f"model={model_name} | generated={now_ist} -->\n\n"
                )
                rpath.write_text(header + res["full_report_markdown"].strip() + "\n", encoding="utf-8")
                summary_rec = {
                    "agent_id": aid,
                    "target": entry["target"],
                    "kind": entry["kind"],
                    "cluster": entry["cluster"],
                    "verdict": res["verdict"],
                    "confidence": res["confidence"],
                    "overfitting_risk": res["overfitting_risk"],
                    "core_diagnosis": res["core_diagnosis"],
                    "top_3_improvements": res["top_3_improvements"],
                    "peak_to_loss_finding": res["peak_to_loss_finding"],
                    "clone_or_dependency_note": res["clone_or_dependency_note"],
                    "pre_registered_test": res["pre_registered_test"],
                    "report_path": entry["report"],
                    "report_bytes": rpath.stat().st_size,
                    "generated_ist": now_ist,
                }
                append_index(summary_rec)
                completed_now += 1
                return {"agent_id": aid, "ok": True, "verdict": res["verdict"], "bytes": summary_rec["report_bytes"]}
            except BudgetExceeded:
                raise
            except Exception as e:
                last_err = f"{type(e).__name__}: {e}"
        failures.append({"agent_id": aid, "target": entry["target"], "error": last_err})
        log(f"FAILED Agent {aid:03d} ({entry['target']}): {last_err}")
        return {"agent_id": aid, "ok": False, "error": last_err}

    # Execute in waves for isolation, stability, and progress visibility
    waves = [selected[i:i + wave_size] for i in range(0, len(selected), wave_size)]
    for w_idx, wave in enumerate(waves, start=1):
        w_ids = f"{wave[0]['agent_id']:03d}-{wave[-1]['agent_id']:03d}"
        phase(f"Wave {w_idx}/{len(waves)} (Agents {w_ids})")
        results = await parallel(wave, run_one)
        ok_n = sum(1 for r in results if r["ok"])
        log(f"Wave {w_idx}/{len(waves)} finished: {ok_n}/{len(wave)} OK (total now {completed_now}/{len(selected)}), tokens={tokens_used()['total_tokens']}")

    FAILED_PATH.write_text(json.dumps(failures, indent=2), encoding="utf-8")
    all_done = load_completed_ids()
    log(f"RUN COMPLETE: {completed_now} new reports written, {len(failures)} failures, {len(all_done)}/200 total reports present.")
    return {
        "completed_now": completed_now,
        "total_done": len(all_done),
        "failures": failures,
        "tokens": tokens_used(),
    }


result = await main()
print(json.dumps(result, indent=2))
