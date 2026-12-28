# continues l_for.py: at the touch, is the good showing of the larger rows due to the last trade or to everything else? (needs only 195K)
from lib23 import *
s = open(W / "l_for.py", encoding="utf-8").read(); exec(s[s.index("g = np"):s.index("Z = np.load")])
c = open(W / "c_points.py", encoding="utf-8").read(); exec(c[c.index("def ridge"):c.index("# entry: rows of 195E")])
day = np.array([r["session"] for r in K]); Y = np.array([r["outcome"] == "held" for r in K]) * 1.; tr = day < "2026-12-01"; te = ~tr
f = lambda X: ridge(X[tr], Y[tr], X[te]); st = evid[:, [5]]; rest = np.delete(evid, 5, 1)
p0, p1, p2 = f(place), f(np.c_[place, st]), f(np.c_[place, st, rest]); q = np.arange(evid.shape[1]) != 5
tell("place -> the document's full model (check)", p0, p2, Y[te], day[te])
tell("place -> with the last trade only", p0, p1, Y[te], day[te])
tell("last trade -> with the other twelve too", p1, p2, Y[te], day[te])
tell("place -> with the other twelve, no last trade", p0, f(np.c_[place, rest]), Y[te], day[te])
# useless numbers in the place of the twelve: how often do they do as well?
u = []
for _ in range(200):
    a, b = g.permutation(tr.sum()), g.permutation(te.sum()); z = ridge(np.c_[place[tr], st[tr], rest[tr][a]], Y[tr], np.c_[place[te], st[te], rest[te][b]]); q = 15 * (z - p1); m = np.abs(q) >= 1
    u.append(((np.sign(q) * (Y[te] - p1))[m].mean() * 100 if m.any() else np.nan))
u = np.array(u); r = 15 * (p2 - p1); m = np.abs(r) >= 1; real = (np.sign(r) * (Y[te] - p1))[m].mean() * 100
print("useless numbers instead of the twelve: larger rows go their way by %+.1f in the middle (%+.1f to %+.1f); as good as the real %+.1f: %d of 200" % (np.nanmedian(u), *np.nanpercentile(u, [2.5, 97.5]), real, (u >= real).sum()))
