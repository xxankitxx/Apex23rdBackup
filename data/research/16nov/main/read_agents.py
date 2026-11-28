"""Print the agents' structured answers from the workflow journal. usage: read_agents.py [key ...] [--brief]"""
import json, sys
J = r"C:\Users\Ankit Madhogaria\.claude\projects\D--ApexOptions\4fc710fd-915d-4b6c-be6c-118168a8b13b\subagents\workflows\wf_d916506b-47b\journal.jsonl"
want = [a for a in sys.argv[1:] if not a.startswith("--")]
brief = "--brief" in sys.argv
started, done = [], {}
for l in open(J, encoding="utf-8"):
    try: r = json.loads(l)
    except Exception: continue
    k = r.get("type") or r.get("event")
    lab = r.get("label") or (r.get("opts") or {}).get("label")
    if k == "started": started.append(lab)
    if k == "result":
        res = r.get("result") or r.get("value") or {}
        if isinstance(res, dict):
            key = (res.get("aspect") or "")[:3] or lab
            done[str(res.get("aspect"))[:40]] = res
print("started:", len(started), "| answered:", len(done), "|", [k[:14] for k in done])
for name, res in done.items():
    if want and not any(w in name for w in want):
        continue
    print("=" * 100); print("ASPECT:", (res.get("aspect") or "")[:200]); print("HEADLINE:", res.get("headline"))
    if brief:
        for p in res.get("proposals", []):
            print(f"  P {p.get('id')} [{p.get('kind')}] clears={p.get('clears_bar')} conf={p.get('confidence')} n={p.get('tested_variants')} p={p.get('p_value')} new={p.get('account_sum_new')} b/w={p.get('days_better')}/{p.get('days_worse')} :: {(p.get('title') or '')[:150]}")
        continue
    for f in res.get("faults", []):
        print("  FAULT:", f.get("title"), "::", (f.get("evidence") or "")[:500])
    for p in res.get("proposals", []):
        print(f"  PROPOSAL {p.get('id')} [{p.get('kind')}] clears_bar={p.get('clears_bar')} conf={p.get('confidence')} tested={p.get('tested_variants')} p={p.get('p_value')} base={p.get('account_sum_baseline')} new={p.get('account_sum_new')} b/w={p.get('days_better')}/{p.get('days_worse')}")
        print("     title:", p.get("title")); print("     books:", p.get("books")); print("     def  :", (p.get("definition") or "")[:800]); print("     evid :", (p.get("evidence") or "")[:800]); print("     risk :", (p.get("risk") or "")[:350])
    for x in res.get("negatives", [])[:16]:
        print("  NEG:", x[:340])
