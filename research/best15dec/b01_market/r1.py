"""Round 1: one tape reading, per book group and side. Static look first, then real runs of every candidate. Resumable: run again until 'left 0'."""
from core import *
FEATS = [k for k in ROWS[0] if k not in ("day", "book", "side", "ret", "t_in", "newext")]
OUT = os.path.join(HERE, "r1_runs.json"); done = json.load(open(OUT)) if os.path.exists(OUT) else {}
cands = []; nstatic = 0
for g in GROUPS:
    for sd in ("*", "CE", "PE"):
        R = [r for r in ROWS if r["book"] in GROUPS[g] and (sd == "*" or r["side"] == sd)]
        if len(R) < 15: continue
        for k in FEATS:
            v = np.array([r[k] for r in R]); qs = sorted(set(round(float(x), 1) for x in np.quantile(v, [.1, .15, .2, .25, .3, .4, .5, .6, .7, .75, .8, .85, .9])))
            for q in qs:
                for c in ((k, None, q), (k, q, None)):
                    nstatic += 1; L, W, B, lg = static(g, sd, [c])
                    if L >= 3 and lg < -0.03 and L > W + B: cands.append((lg, g, sd, [c]))
cands.sort(key=lambda x: x[0])
seen=set(); c2=[]
for x in cands:
    k=sset(x[1],x[2],x[3])
    if k in seen and name(x[1],x[2],x[3]) not in done: continue
    seen.add(k); c2.append(x)
cands=c2
print("static variants", nstatic, "candidates", len(cands))
t0 = time.time(); n = 0
for lg, g, sd, c in cands:
    nm = name(g, sd, c)
    if nm in done: continue
    if time.time() - t0 > 45: break
    rec, *_ = full(mk(g, sd, c), nm, two=False); rec["static"] = [*static(g, sd, c)]; rec["spec"] = [g, sd, c]; done[nm] = rec; n += 1
json.dump(done, open(OUT, "w"), indent=0); left = sum(name(g, sd, c) not in done for _, g, sd, c in cands)
json.dump({"static": nstatic, "cands": len(cands)}, open(os.path.join(HERE, "r1_count.json"), "w"))
print("ran", n, "total", len(done), "left", left)
P = sorted([r for r in done.values() if r["passes"]], key=lambda r: -r["x"])
print("passes", len(P), "strict", sum(r["strict"] for r in P))
for r in P[:25]: print(f"{r['name']:48s} L{r['lost']}/{r['trades']} x{r['x']:.3f} f{r['x_first18']:.2f} l{r['x_last18']:.2f} live{r['x_live']:.2f} c{r['x_costs']:.2f} nb{r['x_nobig']:.2f} big{r['big']} ref{r['refused']} days{r['days']} {'STRICT' if r['strict'] else ''}")
