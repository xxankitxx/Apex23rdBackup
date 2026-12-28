# Part F: splitting a change into place and evidence, in both orders, with the document's own contact model
from lib23 import *
sys.argv = ["x"]
src = open(W / "c_points.py", encoding="utf-8").read(); exec(src[src.index("def ridge"):src.index("# entry: rows of 195E")].replace("return 1 / (1 + np.exp(-np.clip(B @ b, -30, 30)))", "return b, mu, sd"))
Y = np.array([r["outcome"] == "held" for r in K]) * 1.; day = np.array([r["session"] for r in K]); tr = day < "2026-12-01"
b, mu, sd = ridge(np.c_[place, evid][tr], Y[tr], np.c_[place, evid][:1])
def f(P, E, raw=False):
    X = np.clip((np.c_[P, E] - mu) / sd, -5, 5); e = b[0] + X @ b[1:]
    return e if raw else 1 / (1 + np.exp(-np.clip(e, -30, 30)))
p00 = f(place, evid); te = ~tr; print("model same as 195K: %.1e" % np.abs(p00[te] - np.array([float(r["expanded"]) for r in K if r["expanded"]])).max())
# windows of each visit
con = [np.load(W / f"x_con_{a:02d}.npz") for a in (0, 12, 30)]; ids = np.concatenate([c["ids"] for c in con]); w = np.concatenate([c["w"] for c in con])
E = list(read(DOCS / "195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv")); at = {(E[i]["session"], E[i]["key"], E[i]["level_epoch"], E[i]["side"], E[i]["level"]): n for n, i in enumerate(ids)}
def state(j, r, c):
    """the document's readings c seconds after contact; None if there is no usable quote in that second"""
    x = w[j].astype(float); ok = x[:, 5] == 1
    if not ok[c]: return None
    T = np.flatnonzero(ok); T = T[(T >= c - 12) & (T <= c)]; s = 1 if r["side"] == "support" else -1; z, wd = float(r["level"]), float(r["width"])
    M = (x[T, 1] + x[T, 3]) / 2; sp = (x[c, 3] - x[c, 1]) / wd; d = s * (M[-1] - z) / wd
    imb = lambda i: s * (x[i, 2] - x[i, 4]) / (x[i, 2] + x[i, 4]); top, opp = (2, 4) if s == 1 else (4, 2)
    lg = lambda k: math.log(x[c, k] / max(1., np.median(x[T, k])))
    q = imb(c); st = s * (x[c, 0] - M[-1]) / wd
    return [d, sp, r["side"] == "support", min(0, d), r["rr"] == "PE", float(r["expiry"])], [q, q * sp, q - imb(T[0]), s * (M[-1] - M[0]) / wd * 10 / max(1, c - T[0]), s * (M[-1] - M[-2]) / wd if len(T) > 1 else 0., st if math.isfinite(st) else 0., lg(top), lg(opp),
            float(r["old_imb"]), math.log(float(r["contact_s"])), r["source"] == "swing", r["source"] == "prior", r["source"] == "opening"]
chk = []; rows = {5: [], 10: [], 30: []}
for i in np.flatnonzero(te):
    r = K[i]; j = at[(r["session"], r["key"], r["level_epoch"], r["side"], r["level"])]; a = state(j, r, 60)
    chk.append(max(np.abs(np.array(a[0], float) - place[i]).max(), np.abs(np.array(a[1], float) - evid[i]).max()))
    for h in rows:
        if float(r["resolution_s"]) > h:
            c = state(j, r, 60 + h)
            if c: rows[h].append((i, a, c))
print("my readings against 195K at contact: largest difference %.4f on %d visits" % (max(chk), len(chk)))
for h, L in rows.items():
    g0, e0 = np.array([x[1][0] for x in L], float), np.array([x[1][1] for x in L], float); g1, e1 = np.array([x[2][0] for x in L], float), np.array([x[2][1] for x in L], float)
    f00, f10, f01, f11 = f(g0, e0), f(g1, e0), f(g0, e1), f(g1, e1); tot = f11 - f00
    pa, ea, eb, pb = f10 - f00, f11 - f10, f01 - f00, f11 - f01
    gap = np.abs(ea - eb) * 100
    print("\n%d seconds after contact: %d visits still undecided | the parts add up to the change in both orders: %.1e" % (h, len(L), max(np.abs(pa + ea - tot).max(), np.abs(pb + eb - tot).max())))
    print("  change of the chance: middle %.1f points; part of the evidence: middle %.1f (place first), %.1f (evidence first)" % (np.median(np.abs(tot)) * 100, np.median(np.abs(ea)) * 100, np.median(np.abs(eb)) * 100))
    print("  the two orders differ by: middle %.2f, ninth tenth %.2f, largest %.2f points of 100 | in points of 15: middle %.2f, largest %.2f" % (np.median(gap), np.percentile(gap, 90), gap.max(), np.median(gap) * .15, gap.max() * .15))
    big = np.maximum(np.abs(ea), np.abs(eb)) >= .01
    print("  evidence part of one point of 100 or more: %d visits; there the orders disagree in direction in %d (%.1f of 100); differ by more than a third of the larger one in %.1f of 100" % (big.sum(), (np.sign(ea) != np.sign(eb))[big].sum(), (np.sign(ea) != np.sign(eb))[big].mean() * 100, (np.abs(ea - eb) > np.maximum(np.abs(ea), np.abs(eb)) / 3)[big].mean() * 100))
    print("  whole points of 100 printed: another number in %.0f of 100 visits" % ((np.round(ea * 100) != np.round(eb * 100)).mean() * 100))
    L0 = [f(g, e, True) for g, e in ((g0, e0), (g1, e0), (g0, e1), (g1, e1))]; ga = np.abs((L0[3] - L0[1]) - (L0[2] - L0[0])); print("  on the odds scale the orders differ by: middle %.3f, largest %.3f (of a middle change of %.2f)" % (np.median(ga), ga.max(), np.median(np.abs(L0[3] - L0[0]))))
    dz = g1[:, 0] - g0[:, 0]; print("  the 'evidence' reading speed goes with the move in place: correlation %.2f" % np.corrcoef(dz, e1[:, 3])[0, 1])
    k = np.argmax(gap); print("  widest case:", K[L[k][0]]["session"], K[L[k][0]]["key"][10:], "chance %.0f -> %.0f; evidence %+.0f or %+.0f" % (f00[k] * 100, f11[k] * 100, ea[k] * 100, eb[k] * 100))
