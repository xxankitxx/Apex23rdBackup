"""Round 5: two tape readings together, per book and side. Static look over every pair, then real runs of the best. Resumable."""
from core import *
FE = ["pos", "d_ext", "d_opp", "open", "avg", "mv1", "mv5", "mv15", "mv30", "mv60", "r15", "r15_share", "r30_share", "pb5", "pb15", "pb30", "wpos15", "wpos30", "rng", "ext_age", "opp_age", "speed5_15"]
OUT = os.path.join(HERE, "r5_runs.json"); done = json.load(open(OUT)) if os.path.exists(OUT) else {}
CF = os.path.join(HERE, "r5_cands.json")
if not os.path.exists(CF):
    cands = []; ns = 0; seen = set()
    for g in ("Leader", "Edge", "Breakout", "ORB", "ALL"):
        for sd in ("*", "CE", "PE"):
            idx = [i for i, r in enumerate(ROWS) if r["book"] in GROUPS[g] and (sd == "*" or r["side"] == sd)]
            if len(idx) < 20: continue
            cs = []
            for k in FE:
                v = np.array([ROWS[i][k] for i in idx])
                for q in sorted(set(round(float(x), 2) for x in np.quantile(v, [.25, .5, .75]))):
                    cs.append(((k, None, q), frozenset(i for i in idx if ROWS[i][k] < q))); cs.append(((k, q, None), frozenset(i for i in idx if ROWS[i][k] >= q)))
            for a in range(len(cs)):
                for b in range(a + 1, len(cs)):
                    if cs[a][0][0] == cs[b][0][0]: continue
                    ns += 1; S = cs[a][1] & cs[b][1]
                    if len(S) < 5 or S in seen: continue
                    rets = [ROWS[i]["ret"] for i in S]; L = sum(r <= 0 for r in rets); B = sum(r >= 20 for r in rets); W = len(rets) - L - B
                    if B == 0 and L >= 5 and W * 3 <= L:
                        seen.add(S); cands.append((sum(math.log(1 + r / 100) for r in rets), g, sd, [list(cs[a][0]), list(cs[b][0])], [L, W, B]))
    cands.sort(key=lambda x: x[0]); json.dump({"static": ns, "cands": cands}, open(CF, "w"))
C = json.load(open(CF)); cands = C["cands"][:int(os.environ.get("R5_TOP", "160"))]; print("static pairs", C["static"], "candidates", len(C["cands"]), "running top", len(cands))
t0 = time.time(); n = 0; left = 0
for lg, g, sd, c, st in cands:
    c = [tuple(x) for x in c]; nm = name(g, sd, c)
    if nm in done: continue
    if time.time() - t0 > float(os.environ.get("B_SECS", "60")): left += 1; continue
    rec, *_ = full(mk(g, sd, c), nm, two=False); rec["static"] = st; rec["spec"] = [g, sd, c]; done[nm] = rec; n += 1
json.dump(done, open(OUT, "w"), indent=0); print("ran", n, "total", len(done), "left", left)
