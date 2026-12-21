import json, sys, glob
rows = []
for f in sorted(glob.glob(sys.argv[1])): rows += json.load(open(f))
print(len(rows), "variants;", sum(r["passes"] for r in rows), "pass;", sum(r["strict"] for r in rows), "strict")
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1
for r in rows:
    if r["passes"] or r["x"] >= thr:
        print(f"{r['name']:44s} L{r['lost']}/{r['trades']} ({r['lost_change']:+d}) x{r['x']} f18 {r['x_first18']} l18 {r['x_last18']} live {r['x_live']} costs {r['x_costs']} nobig {r['x_nobig']} big {r['big']} ref {r['refused']} days {r['days']} {'PASS' if r['passes'] else ''} {'STRICT' if r['strict'] else ''} {r.get('dec14_15','')}")
