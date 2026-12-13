import os, pickle, sys, warnings, collections
import numpy as np
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
S = M.S; FAMS = M.FAMS
cl = lambda v, a, b: float(np.clip(v, a, b))
def mk(fe, C=0.3):
    def f(tr, te):
        X = np.array([fe(r) for r in tr]); y = np.array([r["won"] for r in tr], int); mu = X.mean(0); sd = X.std(0) + 1e-9
        m = LogisticRegression(C=C, max_iter=1000).fit((X - mu) / sd, y)
        return m.predict_proba((np.array([fe(r) for r in te]) - mu) / sd)[:, 1]
    return f
fam = lambda r: [float(r["fam"] == f) for f in FAMS]
V = {"base (gain, peak, worst, minutes)": M.sfe,
     "gain and minutes only": lambda r: fam(r) + [cl(r["g"], -20, 40), np.log(r["mk"]), cl(r["g"], -20, 40) * np.log(r["mk"])],
     "base + gain by book": lambda r: M.sfe(r) + [cl(r["g"], -20, 40) * float(r["fam"] == f) for f in FAMS[1:]],
     "base + gain split up/down": lambda r: M.sfe(r) + [max(cl(r["g"], -20, 40), 0.0), float(r["g"] > 0)],
     "base + give-back from peak": lambda r: M.sfe(r) + [cl(r["pk"] - r["g"], 0, 40)]}
print("\n== VARIANTS, in the trade (walk-forward)")
for k, fe in V.items():
    p, y, rr = M.wf(S, "won", mk(fe)); 
    by = {f: M.brier(p[np.array([r['fam'] == f for r in rr])], y[np.array([r['fam'] == f for r in rr])]) for f in FAMS}
    print(f"  {k:36s} Brier {M.brier(p, y):.4f}  " + " ".join(f"{f[:6]} {v:.3f}" for f, v in by.items()))
print("\n== VARIANTS, at entry: the book's record bent by the card's own chance for that level")
U = M.U
for tgt, pk, dflt in (("t10", "p10", 48.0), ("t20", "p20", 27.0)):
    p, y, rr = M.wf(U, tgt, M.logit(tgt, ((pk, dflt),))); print(f"  {tgt}: record + card {pk}: {M.brier(p, y):.4f}")
    for lo, hi, n, s, h in M.caltab(p, y, (0, .15, .25, .35, .45, .55, .65, .75, 1.01)): print(f"      said {100*lo:.0f}-{100*hi:.0f}: {n:3d}, said {s:4.1f}, happened {h:4.1f}")
