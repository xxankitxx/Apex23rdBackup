"""Placebo: rule 3 (side that lost) plus refusals made at random at about the same rate as the paper rule adds (about 17 more)."""
import json, random, statistics as S, time
import plab as P
R = P.R; K = R.K
def mk(seed, p):
    rng = random.Random(seed)
    def rule(day, trig, m, t, closed, ctx):
        if P.acct_rest(closed, trig, m["book"], t["rr"], 60): return "rest after a loss"
        return "random" if rng.random() < p else None
    return rule
rows = []; t0 = time.time()
for seed in range(200):
    if time.time() - t0 > 90: break
    by, ref = R.run(mk(seed, 0.07)); sc = K.evaluate(by)
    rows.append({"seed": seed, "end_rs": sc["all36"]["end_rs"], "lost": sc["all36"]["lost"], "trades": sc["all36"]["trades"], "first18": sc["first18"]["end_rs"],
                 "last18": sc["last18"]["end_rs"], "live10": sc["live10"]["end_rs"], "no_big": sc["no_big_days"]["end_rs"], "costs": sc["real_costs"]["end_rs"],
                 "refused": len(ref)})
json.dump(rows, open("placebo_results.json", "w"), indent=0)
def q(key, ref):
    v = sorted(r[key] for r in rows); n = len(v)
    return f"{key:8s} median {v[n//2]:16,.0f}  10th {v[n//10]:16,.0f}  90th {v[9*n//10]:16,.0f}  max {v[-1]:16,.0f} | draws at or above the paper rule ({ref:,.0f}): {sum(x >= ref for x in v)} of {n}"
print(len(rows), "draws; refused median", S.median(r["refused"] for r in rows), "trades median", S.median(r["trades"] for r in rows), "lost median", S.median(r["lost"] for r in rows))
g = json.load(open("grid_results.json"))["fam_sh1.0_90m_r3+"]
print(q("end_rs", g["all36"]["end_rs"])); print(q("first18", g["first18"]["end_rs"])); print(q("last18", g["last18"]["end_rs"]))
print(q("live10", g["live10"]["end_rs"])); print(q("no_big", g["no_big_days"]["end_rs"])); print(q("costs", g["real_costs"]["end_rs"]))
print("draws with losers <=", g["all36"]["lost"], ":", sum(r["lost"] <= g["all36"]["lost"] for r in rows))
print("draws at or above rule 3 alone (1,48,84,34,108):", sum(r["end_rs"] >= 1488434108 for r in rows))
