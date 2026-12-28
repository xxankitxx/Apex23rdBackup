# Part E check: what do 14 useless numbers cost here (the levels of one purchase handed to another), and is a planted effect found?
import sys
src = open("D:/ApexOptions/research/ui30/doc195/23_work/e_trades.py", encoding="utf-8").read()
exec(src[:src.index("for name, txt in")])
g = np.random.default_rng(23)
name = "m10"; o = np.array([r[name] for r in R]); m = np.isin(o, ["up", "down", "neither"]); tr, te = m & (day < "2026-12-01"), m & (day >= "2026-12-01")
v = np.where(o == "up", 1., np.where(o == "down", -1., 0.)); dd = day[te]; U = np.unique(dd)
def fit2(X, y, Z):
    m_, s = X.mean(0), X.std(0); s[s < 1e-8] = 1; N = lambda A: np.clip((A - m_) / s, -5, 5)
    k = LogisticRegression(C=.1, max_iter=300, tol=1e-4).fit(N(X), y); P = k.predict_proba(N(Z)); c = list(k.classes_); return P[:, c.index("up")] - P[:, c.index("down")]
b0 = fit2(base[tr], o[tr], base[te]); e0 = (v[te] - b0) ** 2 / 4
dg = lambda e1: np.array([(e0 - e1)[dd == D].mean() for D in U]).mean()
real = dg((v[te] - fit2(np.c_[base, lv][tr], o[tr], np.c_[base, lv][te])) ** 2 / 4)
t0 = time.time(); u = []
while len(u) < 60 and time.time() - t0 < 55:
    A, B = lv[tr][g.permutation(tr.sum())], lv[te][g.permutation(te.sum())]
    u.append(dg((v[te] - fit2(np.c_[base[tr], A], o[tr], np.c_[base[te], B])) ** 2 / 4))
u = np.array(u); print("real levels %+.5f | useless numbers, %d times: middle %+.5f (%+.5f to %+.5f); as bad as the real ones or worse: %d" % (real, len(u), np.median(u), *np.percentile(u, [2.5, 97.5]), (u <= real).sum()))
# planted: one extra number that truly shifts the balance by the size of section 6 (4.1 points in the chance), same days
p = g.normal(0, 1, len(v)); keep = []
for size in (.041, .082):
    w = []
    for rep in range(6):
        p = g.normal(0, 1, len(v)); o2 = o.copy(); flip = g.random(len(v)) < size * np.abs(p) * 2 / .87
        o2[flip & (p > 0) & (o == "down")] = "up"; o2[flip & (p < 0) & (o == "up")] = "down"
        v2 = np.where(o2 == "up", 1., np.where(o2 == "down", -1., 0.)); q0 = fit2(base[tr], o2[tr], base[te]); q1 = fit2(np.c_[base, p][tr], o2[tr], np.c_[base, p][te])
        d = np.array([(((v2[te] - q0) ** 2 - (v2[te] - q1) ** 2) / 4)[dd == D].mean() for D in U]); w.append((d.mean(), d.mean() / d.std(ddof=1) * math.sqrt(len(d))))
    w = np.array(w); print("planted effect of %.1f points: gain %+.5f on average, found (t over 2.11) in %d of %d" % (size * 100, w[:, 0].mean(), (w[:, 1] > 2.11).sum(), len(w)))
