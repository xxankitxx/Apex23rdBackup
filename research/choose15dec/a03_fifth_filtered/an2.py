import json
J = json.load(open("run2.json")); R = J["rows"]; F = J["four"]
def s(r):
    A1, A2, AL, A = r["added_first18"], r["added_last18"], r["added_live10"], r["added_all36"]
    return (f"{r['name'][:70]:70s} H1 {r['first18']['end_rs']/1e5:7.1f}L | H2 {r['last18']['end_rs']/1e5:7.1f}L | all {r['all36']['end_rs']/1e7:7.2f}cr {r['all36']['trades']:4d} L{r['all36']['lost']:3d} | live {r['live10']['end_rs']/1e5:5.2f}L | cost {r['real_costs']['end_rs']/1e5:7.2f}L | nobig {r['no_big_days']['end_rs']/1e5:6.1f}L "
            f"| addH1 {A1['trades']:3d} L{A1['lost']:3d} {A1['avg_ret_pct']} | addH2 {A2['trades']:3d} L{A2['lost']:3d} {A2['avg_ret_pct']} blk {A2['four_blocked']} | addLive {AL['trades']:3d} L{AL['lost']:3d} {AL['avg_ret_pct']} | d +{r['days_better']} -{r['days_worse']}")
print("FOUR H1 %.1fL H2 %.1fL all %.2fcr live %.2fL cost %.2fL nobig %.1fL" % (F["first18"]["end_rs"]/1e5, F["last18"]["end_rs"]/1e5, F["all36"]["end_rs"]/1e7, F["live10"]["end_rs"]/1e5, F["real_costs"]["end_rs"]/1e5, F["no_big_days"]["end_rs"]/1e5))
one = [r for r in R if r["stage"] == "one factor"]
print("--- one factor"); [print(s(r)) for r in one]
print("--- top 25 by first-18 money (all variants)")
top = sorted(R, key=lambda r: -r["first18"]["end_rs"])
[print(s(r)) for r in top[:25]]
n = len(R); b = lambda k: sum(r[k]["end_rs"] > F[k]["end_rs"] for r in R)
print(n, "variants; beat four on H1", b("first18"), "H2", b("last18"), "all", b("all36"), "live", b("live10"), "cost", b("real_costs"), "nobig", b("no_big_days"))
print("beat four on H2 AND live AND all:", sum(r["last18"]["end_rs"] > F["last18"]["end_rs"] and r["live10"]["end_rs"] > F["live10"]["end_rs"] and r["all36"]["end_rs"] > F["all36"]["end_rs"] for r in R))
t20 = top[:20]; print("of top-20 by H1: beat four on H2", sum(r["last18"]["end_rs"] > F["last18"]["end_rs"] for r in t20), "live", sum(r["live10"]["end_rs"] > F["live10"]["end_rs"] for r in t20))
import statistics as S
xs = [r["first18"]["end_rs"] for r in R]; ys = [r["last18"]["end_rs"] for r in R]
import math
rk = lambda v: [sorted(v).index(x) for x in v]
a, c = rk(xs), rk(ys); ma, mc = S.mean(a), S.mean(c)
print("rank correlation H1 money vs H2 money: %.2f" % (sum((i-ma)*(j-mc) for i, j in zip(a, c)) / math.sqrt(sum((i-ma)**2 for i in a) * sum((j-mc)**2 for j in c))))
tot = lambda k: (sum(r[k]["trades"] for r in R), sum(r[k]["lost"] for r in R), sum((r[k]["avg_ret_pct"] or 0) * r[k]["trades"] for r in R))
for k in ("added_first18", "added_last18", "added_live10"):
    t, l, sr = tot(k); print(k, "pooled over variants: trades", t, "lost", l, "avg ret %.2f" % (sr / t))
print("--- top 12 by H2"); [print(s(r)) for r in sorted(R, key=lambda r: -r["last18"]["end_rs"])[:12]]
