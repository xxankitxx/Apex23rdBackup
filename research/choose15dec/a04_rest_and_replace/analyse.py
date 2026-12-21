"""a04: read summary.json + by.pkl; pick each group's setting on the FIRST 18 days only; save the best rules' ledgers."""
import json, os, pickle, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import kit as K
S = json.load(open(os.path.join(HERE, "summary.json"))); V = S["variants"]; F = S["four"]
inr = K.C.inr


def row(n, v):
    a, l, h1, h2, nb, rc, rl, df = v["all36"], v["live10"], v["first18"], v["last18"], v["no_big_days"], v["real_costs"], v["real_costs_live10"], v["diff"]
    return (f"{n[:52]:52s} L{a['lost']:3d}/{a['trades']:3d} all {inr(a['end_rs']):>17s} | live L{l['lost']:2d}/{l['trades']:2d} {inr(l['end_rs']):>12s} | h1 {inr(h1['end_rs']):>13s} "
            f"| h2 L{h2['lost']:2d}/{h2['trades']:3d} {inr(h2['end_rs']):>15s} | nobig {inr(nb['end_rs']):>13s} | cost {inr(rc['end_rs']):>14s} live {inr(rl['end_rs']):>10s} "
            f"| +{v['days_better_than_four']} -{v['days_worse_than_four']} | rem {df['removed']} (L{df['removed_lost']} W{df['removed_won']}) add {df['added']} (L{df['added_lost']} W{df['added_won']})")


print(row("TODAY'S FOUR", F))
groups = {}
for n, v in V.items():
    groups.setdefault(v["group"], []).append(n)
picks = {}
for g, ns in groups.items():
    print(f"\n== {g}: {len(ns)} variants; beat the four on all36 {sum(V[n]['all36']['end_rs'] > F['all36']['end_rs'] for n in ns)}, on live10 "
          f"{sum(V[n]['live10']['end_rs'] > F['live10']['end_rs'] for n in ns)}, on last18 {sum(V[n]['last18']['end_rs'] > F['last18']['end_rs'] for n in ns)}, "
          f"on first18 {sum(V[n]['first18']['end_rs'] > F['first18']['end_rs'] for n in ns)}, on all four at once "
          f"{sum(all(V[n][k]['end_rs'] > F[k]['end_rs'] for k in ('all36', 'live10', 'last18', 'no_big_days', 'real_costs')) for n in ns)}")
    by1 = sorted(ns, key=lambda n: -V[n]["first18"]["end_rs"])
    picks[g] = by1[0]
    print(" chosen on first 18:"); [print("  ", row(n, V[n])) for n in by1[:3]]
    print(" best on last 18 (hindsight):"); [print("  ", row(n, V[n])) for n in sorted(ns, key=lambda n: -V[n]["last18"]["end_rs"])[:2]]
    print(" best on live 10 (hindsight):"); [print("  ", row(n, V[n])) for n in sorted(ns, key=lambda n: -V[n]["live10"]["end_rs"])[:2]]
allh1 = sorted(V, key=lambda n: -V[n]["first18"]["end_rs"])
print("\n== overall top 8 on first 18"); [print("  ", row(n, V[n])) for n in allh1[:8]]
print("\n== overall top 8 on all 36 (hindsight)"); [print("  ", row(n, V[n])) for n in sorted(V, key=lambda n: -V[n]["all36"]["end_rs"])[:8]]
rob = [n for n in V if all(V[n][k]["end_rs"] > F[k]["end_rs"] for k in ("all36", "live10", "last18", "no_big_days", "real_costs", "first18"))]
print(f"\n== beat the four on all36, live10, first18, last18, no-big-days and real costs together: {len(rob)} of {len(V)}")
[print("  ", row(n, V[n])) for n in sorted(rob, key=lambda n: -V[n]["live10"]["end_rs"])[:25]]
json.dump({"picks_on_first18": picks, "robust": rob}, open(os.path.join(HERE, "picks.json"), "w"), indent=1)
if len(sys.argv) > 1:
    BY = pickle.load(open(os.path.join(HERE, "by.pkl"), "rb"))
    for n in sys.argv[1:]:
        sc = K.save(HERE, "rule_" + n.replace(">", "_to_").replace("+", "_"), BY[n], json.dumps(V[n]["cfg"]) + " | see rest.py docstring", extra=V[n]["diff"])
        print("saved", n, K.line(n, sc))
