"""Print the second workflow's answers (review, verify, port, check, fact-check) from its journal. usage: read_wf2.py [--full]"""
import json, sys
J = r"C:\Users\Ankit Madhogaria\.claude\projects\D--ApexOptions\4fc710fd-915d-4b6c-be6c-118168a8b13b\subagents\workflows\wf_35614ce0-991\journal.jsonl"
full = "--full" in sys.argv
labels, rows = {}, []
for l in open(J, encoding="utf-8"):
    try: r = json.loads(l)
    except Exception: continue
    k = r.get("type") or r.get("event")
    lab = r.get("label") or (r.get("opts") or {}).get("label")
    key = r.get("id") or r.get("callId") or r.get("agentId") or r.get("index")
    if k == "started": labels[key] = lab
    if k == "result": rows.append((labels.get(key) or lab or str(key), r.get("result") or r.get("value")))
print("started", len(labels), "| answered", len(rows), "|", [a for a, _ in rows])
for lab, res in rows:
    print("=" * 110); print("AGENT", lab)
    if not isinstance(res, dict):
        print(str(res)[:1500]); continue
    if "findings" in res:
        print("SUMMARY:", (res.get("summary") or "")[:900])
        for f in res["findings"]:
            print(f"  [{f.get('severity')}] {f.get('file')}:{f.get('line')} {f.get('title')}")
            print("      scenario:", (f.get("failure_scenario") or "")[:(1200 if full else 500)])
            if full: print("      evidence:", (f.get("evidence") or "")[:1200]); print("      fix     :", (f.get("suggested_fix") or "")[:900])
        if full:
            for x in res.get("checked_and_fine", []): print("  OK:", x[:260])
    elif "is_real" in res:
        print(f"  is_real={res.get('is_real')} reproduced={res.get('reproduced')} conf={res.get('confidence')}")
        for k in ("what_i_ran", "outcome", "live_impact_tomorrow", "minimal_fix"):
            print(f"      {k}:", (res.get(k) or "")[:(2500 if full else 600)])
    else:
        print(json.dumps(res, indent=1)[:(6000 if full else 1800)])
