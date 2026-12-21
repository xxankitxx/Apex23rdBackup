import json, sys, plab as P
res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "grid_results.json"))
pat = sys.argv[2] if len(sys.argv) > 2 else ""
for r in sorted(res.values(), key=lambda r: -r["all36"]["end_rs"]):
    if pat in r["name"] or r["name"] in ("four", "rule3_side"): print(P.show(r))
