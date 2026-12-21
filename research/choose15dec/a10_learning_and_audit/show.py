import json, os, sys
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "summary.json"))); R = S["variants"]
def I(x): return f"{x:,.0f}"
def row(r):
    return (f"{r['name'][:52]:52s} L{r['all36']['lost']:4d}/{r['all36']['trades']:4d} all {I(r['all36']['end_rs']):>15s} | live L{r['live10']['lost']:3d}/{r['live10']['trades']:3d} {I(r['live10']['end_rs']):>10s} | "
            f"f18 {I(r['first18']['end_rs']):>11s} l18 {I(r['last18']['end_rs']):>13s} | noBig {I(r['no_big_days']['end_rs']):>12s} | cost {I(r['real_costs']['end_rs']):>12s} cl {I(r['real_costs_live10']['end_rs']):>8s} | +{r['days_better']} -{r['days_worse']} | sw {r['switches']}")
print("validation differing:", S["validation_day_pools_differing"]); print(json.dumps({k: v for k, v in S["diagnostics"].items() if k != "day_pct"}, indent=0))
for f, h in S["first18_selection"].items(): print(f, json.dumps(h))
four = R[0]
print("\n-- fixed + hindsight"); [print(row(r)) for r in R if r["family"] in ("fixed", "hindsight")]
for fam in ("morning", "stay_unless", "free_exit", "free_signal"):
    rs = sorted((r for r in R if r["family"] == fam), key=lambda r: -r["all36"]["end_rs"]); print(f"\n-- {fam} ({len(rs)}): top 6 by all36, worst 2; median all36", I(rs[len(rs)//2]["all36"]["end_rs"]), "median live", I(sorted(r["live10"]["end_rs"] for r in rs)[len(rs)//2]))
    [print(row(r)) for r in rs[:6] + rs[-2:]]
    print("   top 3 by live10:"); [print("  ", row(r)) for r in sorted(rs, key=lambda r: -r["live10"]["end_rs"])[:3]]
print("\nsaved:")
for n in ("best1", "best2", "best3", "first18_pick_morning", "first18_pick_free_exit"):
    j = json.load(open(n + ".json")); r = next(r for r in R if r["name"] == j["how"]); print(n, row(r)); 
    if len(sys.argv) > 1: print("   ", json.dumps(r["choices"]))
h = next(r for r in R if r["name"].startswith("HINDSIGHT ceiling")); print(json.dumps(h["choices"]))
