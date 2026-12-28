# Part C: is the score limited to 15, what would it have shown in December, and what do useless numbers earn?
from lib23 import *
g = np.random.default_rng(23)
# 1. bound: chances of up first / down first / neither from anywhere in the triangle
p = g.dirichlet([.3, .3, .3], (2, 1000000)); Bw, Bo = p[0, :, 0] - p[0, :, 1], p[1, :, 0] - p[1, :, 1]
pts = 15 * np.clip((Bw - Bo) / 2, -1, 1); print("1,000,000 random pairs of forecasts, quality 1: largest |points| %.4f; clip ever needed: %d times" % (np.abs(pts).max(), (np.abs((Bw - Bo) / 2) > 1).sum()))
print("corner: without -1, with +1 ->", 15 * np.clip((1 - -1) / 2, -1, 1), "; quality 1.2 ->", 15 * 1.2 * 1.0)

def ridge(X, y, Z, lam=10.):
    mu, sd = X.mean(0), X.std(0); sd[sd < 1e-8] = 1
    N = lambda A: np.c_[np.ones(len(A)), np.clip((A - mu) / sd, -5, 5)]
    A, B = N(X), N(Z); b = np.zeros(A.shape[1]); I = np.diag([0] + [lam] * (len(b) - 1))
    for _ in range(30):
        h = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30))); st = np.linalg.solve((A.T * (h * (1 - h))) @ A + I, A.T @ (h - y) + I @ b); b -= st
        if np.abs(st).max() < 1e-7: break
    return 1 / (1 + np.exp(-np.clip(B @ b, -30, 30)))
fl = lambda rows, c: np.array([float(r[c]) for r in rows])
# contact: rows of 195K
K = list(read(DOCS / "195K_AT_CONTACT_25DEC.csv")); d, sp, q = fl(K, "distance"), fl(K, "spread"), fl(K, "queue")
place = np.c_[d, sp, [r["side"] == "support" for r in K], np.minimum(0, d), [r["rr"] == "PE" for r in K], fl(K, "expiry")].astype(float)
evid = np.c_[q, q * sp, fl(K, "queue_change"), fl(K, "speed"), fl(K, "step"), fl(K, "stretch"), fl(K, "own"), fl(K, "opposite"), fl(K, "old_imb"), np.log(fl(K, "contact_s")),
             [r["source"] == "swing" for r in K], [r["source"] == "prior" for r in K], [r["source"] == "opening" for r in K]].astype(float)
# entry: rows of 195E
E = [r for r in read(DOCS / "195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv") if r["outcome"] in ("held", "broke")]
D = fl(E, "distance_w"); m = fl(E, "move60_w"); v = fl(E, "range_w"); ss = fl(E, "spread_w"); qi = fl(E, "queue_imbalance")
place2 = np.c_[[r["side"] == "support" for r in E], np.log(D), np.minimum(D, 10), fl(E, "expiry_day"), [r["rr"] == "PE" for r in E]].astype(float)
evid2 = np.c_[np.clip(m, -8, 8), np.abs(np.clip(m, -8, 8)), np.log1p(v), np.log1p(fl(E, "churn_w")), np.log(fl(E, "width_pct")), ss, qi,
              [r["source"] == "swing" for r in E], [r["source"] == "prior" for r in E], [r["source"] == "opening" for r in E], m / (v + 1), qi * ss].astype(float)
save = {}
for name, rows, P, Ev, check in (("at contact", K, place, evid, ("location", "expanded")), ("from entry", E, place2, evid2, None)):
    y = np.array([r["outcome"] == "held" for r in rows]).astype(float); day = np.array([r["session"] for r in rows]); tr = day < "2026-12-01"; te = ~tr
    pg = ridge(P[tr], y[tr], P[te]); X = np.c_[P, Ev]; pf = ridge(X[tr], y[tr], X[te]); yt = y[te]
    if check: print("same forecasts as 195K: place %.1e, expanded %.1e" % tuple(np.abs(np.array([float(r[c]) for r, t in zip(rows, te) if t]) - pp).max() for c, pp in zip(check, (pg, pf))))
    pts = 15 * np.clip(((2 * pf - 1) - (2 * pg - 1)) / 2, -1, 1); a = np.abs(pts)
    print("\n%s: %d visits in December, error %.6f -> %.6f" % (name, len(yt), ((yt - pg) ** 2).mean(), ((yt - pf) ** 2).mean()))
    print("  points: middle size %.2f, ninth tenth %.2f, 99 of 100 below %.2f, largest %.2f | 1 or more: %.1f %% | 3 or more: %.1f %% | shown as 0 when rounded: %.0f %%" %
          (np.median(a), np.percentile(a, 90), np.percentile(a, 99), a.max(), (a >= 1).mean() * 100, (a >= 3).mean() * 100, (a < .5).mean() * 100))
    right = np.sign(pts) * (yt - pg); dd = day[te]; print("  points of 1 or more: %d, went the way they pointed more than the place said by %.1f in 100" % ((a >= 1).sum(), right[a >= 1].mean() * 100))
    r1 = []
    for _ in range(200):
        i1, i2 = g.permutation(tr.sum()), g.permutation(te.sum()); Z1 = np.c_[P[tr], Ev[tr][i1]]; Z2 = np.c_[P[te], Ev[te][i2]]
        pu = ridge(Z1, y[tr], Z2); r1.append((np.median(np.abs(15 * (pu - pg))), np.percentile(np.abs(15 * (pu - pg)), 99), (np.abs(15 * (pu - pg)) >= 1).mean(), ((yt - pg) ** 2 - (yt - pu) ** 2).mean()))
    r1 = np.array(r1); print("  useless numbers (200 times): middle size %.2f (%.2f to %.2f), 99 of 100 below %.2f, 1 or more %.1f %%; error change %+.5f" % (r1[:, 0].mean(), *np.percentile(r1[:, 0], [2.5, 97.5]), r1[:, 1].mean(), r1[:, 2].mean() * 100, r1[:, 3].mean()))
    save[name.replace(" ", "_")] = np.c_[pg, pf, yt]; save[name.replace(" ", "_") + "_day"] = dd
np.savez(W / "c_out.npz", **save)
