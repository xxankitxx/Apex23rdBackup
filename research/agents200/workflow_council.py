import json
import pathlib
from collections import defaultdict, Counter
from datetime import datetime, timezone, timedelta

ROOT = pathlib.Path(WORKSPACES[0]) if WORKSPACES else pathlib.Path(r"D:\ApexOptions")
BASE = ROOT / "research" / "agents200"
INDEX_PATH = BASE / "reports_index.jsonl"
PANEL_DIR = BASE / "panel"
IST = timezone(timedelta(hours=5, minutes=30))

CLUSTER_SCHEMA = {
    "type": "object",
    "required": [
        "cluster",
        "agent_count",
        "verdict_summary",
        "true_distinct_ideas",
        "strongest_leads",
        "shared_failure_modes",
        "peak_to_loss_patterns",
        "top_experiments",
        "retire_recommendations",
        "panel_markdown",
    ],
    "properties": {
        "cluster": {"type": "string"},
        "agent_count": {"type": "integer"},
        "verdict_summary": {"type": "string"},
        "true_distinct_ideas": {"type": "string"},
        "strongest_leads": {"type": "array", "items": {"type": "string"}},
        "shared_failure_modes": {"type": "array", "items": {"type": "string"}},
        "peak_to_loss_patterns": {"type": "string"},
        "top_experiments": {"type": "array", "items": {"type": "string"}},
        "retire_recommendations": {"type": "array", "items": {"type": "string"}},
        "panel_markdown": {"type": "string"},
    },
}

SYNTH_SCHEMA = {
    "type": "object",
    "required": ["role", "key_arguments", "challenges_to_others", "final_recommendations", "memo_markdown"],
    "properties": {
        "role": {"type": "string"},
        "key_arguments": {"type": "array", "items": {"type": "string"}},
        "challenges_to_others": {"type": "array", "items": {"type": "string"}},
        "final_recommendations": {"type": "array", "items": {"type": "string"}},
        "memo_markdown": {"type": "string"},
    },
}


def load_all_summaries():
    by_id = {}
    for ln in INDEX_PATH.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            rec = json.loads(ln)
            by_id[int(rec["agent_id"])] = rec
    return [by_id[k] for k in sorted(by_id)]


def format_cluster_input(cluster: str, recs: list) -> str:
    lines = [f"# Cluster `{cluster}` — {len(recs)} Individual Agent Reports", ""]
    vc = Counter(r["verdict"] for r in recs)
    oc = Counter(r["overfitting_risk"] for r in recs)
    lines.append(f"- Verdicts: `{dict(vc)}` | Overfitting risk: `{dict(oc)}`")
    lines.append("")
    for r in recs:
        lines.append(f"## Agent {r['agent_id']:03d} — `{r['target']}` | `{r['verdict']}` | conf=`{r['confidence']}` | overfit=`{r['overfitting_risk']}`")
        lines.append(f"- Diagnosis: {r['core_diagnosis']}")
        lines.append(f"- Peak-to-loss: {r['peak_to_loss_finding']}")
        lines.append(f"- Overlap/Dep: {r['clone_or_dependency_note']}")
        lines.append(f"- Improvements: " + " | ".join(r["top_3_improvements"]))
        lines.append(f"- Pre-reg test: {r['pre_registered_test']}")
        lines.append("")
    return "\n".join(lines)


async def main():
    PANEL_DIR.mkdir(parents=True, exist_ok=True)
    recs = load_all_summaries()
    log(f"Loaded {len(recs)} individual agent summaries for Joint Council.")
    assert len(recs) >= 190, f"Too few completed reports ({len(recs)}); finish Stage 1 first."

    by_cluster = defaultdict(list)
    for r in recs:
        by_cluster[r["cluster"]].append(r)

    clusters = sorted(by_cluster.keys())
    phase("Council Round 1 — 10 Family/Domain Panel Chairs")

    def make_r1(cluster):
        packet = format_cluster_input(cluster, by_cluster[cluster])
        prompt = f"""You are the **Round-1 Panel Chair** for cluster **`{cluster}`** ({len(by_cluster[cluster])} independent ApexOptions agents have already completed their isolated reports; their verified structured outputs appear below).

Your job: synthesize EVERY agent in your cluster rigorously (without double-counting clones!), highlight disagreements between agents, expose peak-to-loss reversal mechanisms, separate genuine leads from hindsight noise, and deliver:
1. Verdict & Overfitting Tally across all {len(by_cluster[cluster])} agents
2. Clone / Effective Independent-Idea Count inside this cluster
3. Strongest Leads (if any — explicitly say if ZERO passed!)
4. Shared Failure Modes (costs, slippage, regime bleed, expiry-day single-second noise, premature/late exits)
5. Peak-to-Loss Reversal Autopsy for this family
6. Concrete Pre-Registered Improvement Experiments (max 5 — ranked by signal/noise, zero hindsight)
7. Retirement Candidates vs Safe-Keep List (calling out dependencies!)

Be mercilessly honest and cite exact agent IDs (`Agent 012`, etc.) and exact figures from their summaries. Do NOT invent numbers. Return via `finish`."""
        return agent(
            prompt=prompt + "\n\n" + packet,
            schema=CLUSTER_SCHEMA,
            role=f"R1 Chair · {cluster[:20]}",
            type_name="research",
            workspace="inherit",
            model="pro",
        )

    # Run in 2 waves of 5 for stability
    r1_results = []
    for i in range(0, len(clusters), 5):
        batch = clusters[i:i+5]
        res = await parallel(batch, make_r1)
        r1_results.extend(res)
        for item in res:
            p = PANEL_DIR / f"r1_{item['cluster']}.md"
            p.write_text(f"# Round-1 Panel Report — `{item['cluster']}`\n\n" + item["panel_markdown"].strip() + "\n", encoding="utf-8")
        log(f"Round-1 batch {i//5 + 1} done ({len(r1_results)}/{len(clusters)} chairs).")

    # Global verdict table across all 200
    g_verdicts = Counter(r["verdict"] for r in recs)
    g_overfit = Counter(r["overfitting_risk"] for r in recs)
    g_conf = Counter(r["confidence"] for r in recs)
    r1_digest = (
        f"# Global 200-Agent Tally\n"
        f"- Total reports: {len(recs)}\n"
        f"- Verdicts: {dict(g_verdicts)}\n"
        f"- Overfitting risk: {dict(g_overfit)}\n"
        f"- Confidence: {dict(g_conf)}\n\n"
    )
    for item in r1_results:
        r1_digest += (
            f"## Cluster `{item['cluster']}` ({item['agent_count']} agents)\n"
            f"- Verdicts: {item['verdict_summary']}\n"
            f"- Distinct ideas: {item['true_distinct_ideas']}\n"
            f"- Strongest leads: " + " | ".join(item["strongest_leads"]) + "\n"
            f"- Failure modes: " + " | ".join(item["shared_failure_modes"]) + "\n"
            f"- Peak-to-loss: {item['peak_to_loss_patterns']}\n"
            f"- Top experiments: " + " | ".join(item["top_experiments"]) + "\n"
            f"- Retire list: " + " | ".join(item["retire_recommendations"]) + "\n\n"
        )

    phase("Council Round 2 — 4 Cross-Examining Specialist Chairs ('Sitting Together')")
    r2_specs = [
        (
            "Head of Research & Strategy Design",
            "r2_research_strategy.md",
            "Decide which shadow books deserve improvement/testing, which to leave untouched, which to retire now vs later, and synthesize the top 5-7 genuinely distinct, non-overlapping hypotheses that emerged across all 200 reports (including any cross-family combinations worth pre-registering). Challenge Round-1 chairs where they propose redundant tweaks on clones.",
        ),
        (
            "Adversarial Statistician & Red-Team Skeptic",
            "r2_red_team_stats.md",
            "Try to KILL every single Round-1 recommendation! Attack hindsight bias, multiple-testing inflation (1,300+ historical sweeps + 1,026 Doc 209 scans + 200 agent reports!), clone double-counting, expiry-day single-second sensitivity, and weak controls (random_entry 4m vs 13m). Specify exact mathematical promotion/demotion/GO/KILL gates so ApexOptions stops chasing noise.",
        ),
        (
            "Execution, Cost & Peak-to-Loss Risk Officer",
            "r2_execution_risk.md",
            "Synthesize every peak-to-loss finding across all 10 clusters. Explain cleanly why rule-price floors and naive early exits keep losing money or killing runners (E · Trade state -Rs 1.85L, Summit early sale -Rs 1.73L). Propose a mathematically honest funded-break-even, full-size bid-depth, slippage & giveback-hazard framework powered by `observed_peaks`.",
        ),
        (
            "Chief Systems & Day-by-Day Evolution Architect",
            "r2_evolution_architect.md",
            "Design the concrete DAY-BY-DAY evolution operating system for ApexOptions: exact nightly pipeline after close, how Shadow 24 / S/R extremes / `track.py` / `observed_peaks` / matched random controls feed a daily dashboard & journal WITHOUT auto-promoting or overfitting, exact phased retirement plan (32 safe now + 65 coupled), Doc 180 Phase-0 bug closure order, and latency/thermal/observer hardening (66 ms -> ~34 ms).",
        ),
    ]

    r2_results = await parallel(
        r2_specs,
        lambda spec: agent(
            prompt=(
                f"You are sitting on the **Round-2 Joint Council** as **{spec[0]}**.\n"
                f"All 200 individual agents have finished, and all 10 Round-1 Panel Chairs have submitted their digests below.\n\n"
                f"Your mandate: {spec[2]}\n\n"
                f"Be crisp, tough, evidence-backed, and specific. Explicitly name clusters, books, and agent IDs. Return via `finish`.\n\n"
                + r1_digest
            ),
            schema=SYNTH_SCHEMA,
            role=f"R2 · {spec[0][:24]}",
            type_name="research",
            workspace="inherit",
            model="pro",
        ),
    )
    for (rname, fname, _), res in zip(r2_specs, r2_results):
        (PANEL_DIR / fname).write_text(f"# Round-2 Debate Memo — {rname}\n\n" + res["memo_markdown"].strip() + "\n", encoding="utf-8")

    phase("Council Round 3 — Final Unified Synthesis")
    r2_digest = ""
    for res in r2_results:
        r2_digest += (
            f"## {res['role']}\n"
            f"- Key arguments: " + " | ".join(res["key_arguments"]) + "\n"
            f"- Challenges raised: " + " | ".join(res["challenges_to_others"]) + "\n"
            f"- Final recommendations: " + " | ".join(res["final_recommendations"]) + "\n\n"
            + res["memo_markdown"][:6000] + "\n\n---\n\n"
        )

    final = await agent(
        prompt=(
            "You are the **Final Council Chair** presiding over the joint sitting of all **200 independent ApexOptions agents** "
            "(171 paper/shadow books + 24 Shadow-24 variants + S/R extremes + retired `r002` + 3 cross-cutting specialists).\n\n"
            "Synthesize Round 1 (10 cluster panels) and Round 2 (4 debating specialist chairs) into ONE authoritative, crystal-clear, "
            "actionable master document (`COUNCIL_SYNTHESIS.md`) that answers the owner's exact questions:\n"
            "1. **Executive Verdict from 200 Agents** (verdict/overfitting tallies, honest bottom line: what works, what loses, what is unproven)\n"
            "2. **What the 200 Agents Agreed On vs Where They Clashed** (explicitly adjudicate every clash — e.g., early-exit profit-locks vs runner preservation, Summit vs Pair, Shadow 24, S/R extremes, retiring dead books)\n"
            "3. **How to Improve the Shadow Books & Paper Books** (tiered table: Freeze & Protect | Pre-Registered Isolated Tests | Fix Bugs First | Track Only | Safe Retire Now [~32] vs Coupled Retire [~65] — NO random tweaking of 171 clones!)\n"
            "4. **Peak-to-Loss Reversals — The Definitive Answer** (why they happen, why naive fixes lost ₹1.85L/₹1.73L, and the exact honest `observed_peaks` + funded break-even experiment)\n"
            "5. **How the System Evolves & Improves Day by Day (30/60/90-Day Blueprint)** — concrete daily/weekly/monthly feedback loop (what runs every night after close, what gets logged, exact OOS graduation gates, zero-overfitting rules, latency/reliability & Phase-0 bug closure roadmap)\n"
            "6. **Immediate Owner Decision Checklist** (the smallest set of YES/NO decisions to unlock clean progress starting tomorrow, 29 Dec expiry).\n\n"
            "Write crisp, direct, honest Markdown with concrete tables and exact numbers — NO hype, NO invented metrics. Return via `finish`.\n\n"
            + r1_digest[:18000] + "\n\n# ROUND-2 DEBATE MEMOS\n\n" + r2_digest[:28000]
        ),
        schema={"type": "string"},
        role="Final Council Chair",
        type_name="research",
        workspace="inherit",
        model="pro",
    )

    now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")
    synth_path = BASE / "COUNCIL_SYNTHESIS.md"
    synth_path.write_text(
        f"# ApexOptions — 200-Agent Independent Audit & Joint Council Synthesis\n\n"
        f"**Generated**: {now_ist} · **Reports synthesized**: {len(recs)} / 200\n\n"
        + final.strip() + "\n",
        encoding="utf-8",
    )

    # Generate master README index linking all 200 reports + council docs
    idx_lines = [
        "# ApexOptions — 200-Agent Individual Reports & Joint Council Index",
        "",
        f"- **Generated**: {now_ist}",
        f"- **Master Council Synthesis**: [COUNCIL_SYNTHESIS.md](COUNCIL_SYNTHESIS.md)",
        "- **Round-1 Cluster Panel Reports**: " + ", ".join(f"[`{c}`](panel/r1_{c}.md)" for c in clusters),
        "- **Round-2 Cross-Exam Debate Memos**: [Research & Strategy](panel/r2_research_strategy.md) · [Red-Team & Stats](panel/r2_red_team_stats.md) · [Execution & Risk](panel/r2_execution_risk.md) · [Evolution Architect](panel/r2_evolution_architect.md)",
        "",
        f"## Verdict Tally ({len(recs)} / 200 completed)",
        f"- **Verdicts**: `{dict(g_verdicts)}`",
        f"- **Overfitting risk**: `{dict(g_overfit)}`",
        f"- **Confidence**: `{dict(g_conf)}`",
        "",
        "## All 200 Individual Agent Reports",
        "",
        "| # | Target | Cluster | Verdict | Conf | Overfit | Report |",
        "|---:|---|---|---|---|---|---|",
    ]
    for r in recs:
        rel = r["report_path"].replace("research/agents200/", "")
        idx_lines.append(
            f"| {r['agent_id']:03d} | `{r['target']}` | `{r['cluster']}` | `{r['verdict']}` | {r['confidence']} | {r['overfitting_risk']} | [{pathlib.Path(rel).name}]({rel}) |"
        )
    (BASE / "README.md").write_text("\n".join(idx_lines) + "\n", encoding="utf-8")

    log(f"COUNCIL COMPLETE! Saved {synth_path.name}, README.md, 10 R1 panels, 4 R2 memos. Tokens={tokens_used()['total_tokens']}")
    return {
        "reports_synthesized": len(recs),
        "verdicts": dict(g_verdicts),
        "overfitting": dict(g_overfit),
        "synthesis_path": str(synth_path),
        "tokens": tokens_used(),
    }


result = await main()
print(json.dumps(result, indent=2))
