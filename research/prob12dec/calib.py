"""12 Dec: (1) can the card's own entry chances be straightened by a counted correction, walk-forward?
(2) the in-trade chance: strength of the fit, readings every 30 s instead of fixed minute marks. Reads out/u.pkl."""
import os, pickle, sys, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import model as M
U = M.U; FAMS = M.FAMS
lg = lambda p: float(np.log(np.clip(p, 1, 99) / (100 - np.clip(p, 1, 99))))
C = [r for r in U if r["p10"] is not None and r["status"] != "uncalibrated"]
print(f"== 1. entry chips straightened (walk-forward, {len(C)} carded entries)")
def platt(pk, tk):
    def f(tr, te):
        X = np.array([[lg(r[pk])] for r in tr]); y = np.array([r[tk] for r in tr], int)
        if y.min() == y.max(): return [y.mean()] * len(te)
        m = LogisticRegression(C=1.0, max_iter=500).fit(X, y)
        return m.predict_proba(np.array([[lg(r[pk])] for r in te]))[:, 1]
    return f
def shift(pk, tk):                                   # one counted number: the average gap so far, added in log-odds
    def f(tr, te):
        y = np.mean([r[tk] for r in tr]); s = np.mean([r[pk] for r in tr]) / 100
        d = np.log(max(y, .01) / (1 - min(y, .99))) - np.log(s / (1 - s))
        return [1 / (1 + np.exp(-(lg(r[pk]) + d))) for r in te]
    return f
for pk, tk, nm in (("p10", "t10", "+10 % while held"), ("p20", "t20", "+20 % while held"), ("p30", "t30", "+30 % while held"), ("p_stop", "cstop", "stop first (card's clock)")):
    rows = [r for r in C if r[pk] is not None]
    p0, y, rr = M.wf(rows, tk, lambda tr, te: [r[pk] / 100 for r in te])
    pf, _, _ = M.wf(rows, tk, M.flat(tk)); pp, _, _ = M.wf(rows, tk, platt(pk, tk)); ps, _, _ = M.wf(rows, tk, shift(pk, tk))
    print(f"  {nm:28s} n {len(y)}: happened {100*y.mean():.1f} | card {M.brier(p0,y):.4f} (said {100*p0.mean():.1f}) | flat {M.brier(pf,y):.4f} | card+shift {M.brier(ps,y):.4f} (said {100*ps.mean():.1f}) | card refit {M.brier(pp,y):.4f} (said {100*pp.mean():.1f})")
# ---- 2. in-trade
S = []
for r in U:
    g, n = r["g"], r["n"]
    for s in range(30, min(n, 3600), 30):
        S.append(dict(day=r["day"], fam=r["fam"], kind=r["kind"], mk=s / 60.0, g=float(g[s]), won=r["won"], t_in=r["t_in"], ret=r["ret"]))
print(f"\n== 2. in the trade, read every 30 s up to 60 min: {len(S)} readings of {len(U)} trades")
cl = lambda v, a, b: float(np.clip(v, a, b))
fe = lambda r: [float(r["fam"] == f) for f in FAMS] + [cl(r["g"], -20, 40), np.log(cl(r["mk"], .5, 30)), cl(r["g"], -20, 40) * np.log(cl(r["mk"], .5, 30))]
def fit(tr, C):
    X = np.array([fe(r) for r in tr]); y = np.array([r["won"] for r in tr], int); mu = X.mean(0); sd = X.std(0) + 1e-9
    w = np.array([1.0 / sum(1 for _ in ()) if False else 1.0 for _ in tr])
    m = LogisticRegression(C=C, max_iter=1000).fit((X - mu) / sd, y)
    return m, mu, sd
def mk(C):
    def f(tr, te):
        m, mu, sd = fit(tr, C); return m.predict_proba((np.array([fe(r) for r in te]) - mu) / sd)[:, 1]
    return f
pf, y, rr = M.wf(S, "won", M.flat("won")); print(f"  flat number: {M.brier(pf, y):.4f}")
best = None
for Cx in (1.0, 0.1, 0.01, 0.002):
    p, _, _ = M.wf(S, "won", mk(Cx)); print(f"  fitted, strength C={Cx}: {M.brier(p, y):.4f}  said {100*p.mean():.1f} happened {100*y.mean():.1f}")
    if best is None or M.brier(p, y) < best[0]: best = (M.brier(p, y), Cx, p)
b, Cx, p = best
print(f"  kept C={Cx}. Said against happened (unseen days):")
for lo, hi, n, s, h in M.caltab(p, y, (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.01)): print(f"      said {100*lo:3.0f}-{100*hi:3.0f}: {n:5d} readings, said {s:5.1f}, happened {h:5.1f}  ({h - s:+.1f})")
tr_ = {}
for q, r in zip(p, rr): tr_.setdefault((r["day"], r["fam"], r["t_in"]), []).append((q, r["won"]))
a = np.array([np.mean([x for x, _ in v]) for v in tr_.values()]); w = np.array([v[0][1] for v in tr_.values()], float)
print(f"  per trade (each trade one vote, {len(a)} trades): average said {100*a.mean():.1f}, won {100*w.mean():.1f}")
for k in ("replay", "live"):
    m = np.array([r["kind"] == k for r in rr]); print(f"  {k:6s}: n {m.sum():5d}  fitted {M.brier(p[m], y[m]):.4f}  flat {M.brier(pf[m], y[m]):.4f}  said {100*p[m].mean():.1f} happened {100*y[m].mean():.1f}")
for f in FAMS:
    m = np.array([r["fam"] == f for r in rr]); print(f"  {f:11s}: n {m.sum():5d}  fitted {M.brier(p[m], y[m]):.4f}  flat {M.brier(pf[m], y[m]):.4f}  said {100*p[m].mean():.1f} happened {100*y[m].mean():.1f}")
print("  what a reading meant (unseen days): trades ever read at or under 25 in 100, and at or over 75 in 100")
for nm, test in (("ever <= 25", lambda v: min(x for x, _ in v) <= .25), ("ever >= 75", lambda v: max(x for x, _ in v) >= .75), ("first reading >= 60 (30 s in)", lambda v: v[0][0] >= .6), ("first reading <= 40 (30 s in)", lambda v: v[0][0] <= .4)):
    v = [x for x in tr_.values() if test(x)]; print(f"      {nm:30s}: {len(v):3d} trades, won {sum(x[0][1] for x in v)} ({100*np.mean([x[0][1] for x in v]):.0f} %)")
pickle.dump(dict(p=p, y=y, rr=rr, pf=pf, C=Cx), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "calib.pkl"), "wb"))
