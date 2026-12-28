# Part H: does what happens DURING the test of a level tell whether it will hold? (7.B, "while a test remains active")
from lib23 import *
sys.argv = ["x"]
src = open(W / "f_split.py", encoding="utf-8").read(); src = src[src.index("# windows of each visit"):src.index("chk = []")]
s2 = open(W / "c_points.py", encoding="utf-8").read(); exec(s2[s2.index("def ridge"):s2.index("# entry: rows of 195E")]); exec(src)
g = np.random.default_rng(23)
def course(j, r, h):
    """what the test has shown from contact to h seconds later"""
    x = w[j].astype(float); ok = x[:, 5] == 1; T = np.flatnonzero(ok); T = T[(T >= 60) & (T <= 60 + h)]; s = 1 if r["side"] == "support" else -1
    d = s * ((x[T, 1] + x[T, 3]) / 2 - float(r["level"])) / float(r["width"]); sg = np.sign(d); sg = sg[sg != 0]
    return [d.max() - d[0], d[0] - d.min(), (d < 0).mean(), (np.diff(sg) != 0).sum()]
for h in (10, 30):
    P, Ev, C, Y, D = [], [], [], [], []
    for r in K:
        if float(r["resolution_s"]) <= h: continue
        j = at[(r["session"], r["key"], r["level_epoch"], r["side"], r["level"])]; c = state(j, r, 60 + h)
        if c: P.append(c[0]); Ev.append(c[1]); C.append(course(j, r, h)); Y.append(r["outcome"] == "held"); D.append(r["session"])
    P, Ev, C, Y, D = np.array(P, float), np.array(Ev, float), np.array(C, float), np.array(Y, float), np.array(D); tr = D < "2026-12-01"; te = ~tr
    last = Ev[:, [5]]; rest = np.c_[np.delete(Ev, 5, 1), C]; f = lambda X: ridge(X[tr], Y[tr], X[te]); e = lambda p: (Y[te] - p) ** 2; U = np.unique(D[te])
    e0, e1, e2 = e(f(P)), e(f(np.c_[P, last])), e(f(np.c_[P, last, rest])); av = (Y[te] - Y[tr].mean()) ** 2
    print("\n%d seconds into the test: taught on %d, judged on %d visits, %d days; held %.1f of 100 | error: average %.5f, place %.5f, + last trade %.5f, + everything %.5f" % (h, tr.sum(), te.sum(), len(U), Y[te].mean() * 100, av.mean(), e0.mean(), e1.mean(), e2.mean()))
    dg = lambda a: np.array([a[D[te] == q].mean() for q in U])
    for nm, a in (("place against the average", av - e0), ("last trade", e0 - e1), ("everything else the test showed", e1 - e2), ("only the course (4 numbers)", e1 - e(f(np.c_[P, last, C]))), ("only the order queue (6)", e1 - e(f(np.c_[P, last, Ev[:, [0, 1, 2, 6, 7, 8]]])))):
        v = dg(a); m, lo, hi = day_range(v); sd = v.std(ddof=1); print("  %-34s gain %+.5f (%+.5f to %+.5f), better on %2d of %d days; days needed %s, at the upper end %s; these days could have shown %.5f" % (nm, m, lo, hi, (v > 0).sum(), len(v), need(m, sd), need(hi, sd), smallest(sd, len(v))))
    u = []
    for _ in range(200):
        a, b = g.permutation(tr.sum()), g.permutation(te.sum()); Z1, Z2 = np.c_[P[tr], last[tr], rest[tr][a]], np.c_[P[te], last[te], rest[te][b]]; u.append(dg(e1 - (Y[te] - ridge(Z1, Y[tr], Z2)) ** 2).mean())
    real = dg(e1 - e2).mean(); print("  useless numbers instead: middle %+.5f (%+.5f to %+.5f); as good as the real ones or better: %d of 200" % (np.median(u), *np.percentile(u, [2.5, 97.5]), (np.array(u) >= real).sum()))
