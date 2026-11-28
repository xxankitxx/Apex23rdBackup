"""round 2 of the LOMO CV inside found (normal days): interaction features, strict stability, rule lists."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import cv as C
import run_cv as R
from run_rules import oof_rules

t0 = time.time()
FE = C.BASE + C.DER
out = []


def blocks_of(tr, name):
    for b, (a, z) in C.BLOCKS.items():
        sub = tr[(tr.minute >= a) & (tr.minute <= z)] if len(tr) else tr
        R.show(f"    {name} {b}", sub)


for allow in (1, 0):
    for q in (0.03, 0.08):
        tr, kept = R.oof(alpha=50.0, cmin=0.02, allow=allow, q=q, feats=FE)
        s = R.show(f"ridge+inter allow{allow} q{q}", tr); out.append(dict(cfg=f"ridge+inter allow{allow} q{q}", **s))
        if allow == 1 and q == 0.08:
            blocks_of(tr, "ridge+inter")
print("t", round(time.time() - t0))
for kw in (dict(depth=1, n_rules=2), dict(depth=2, n_rules=2)):
    tr, learned = oof_rules(feats=FE, **kw)
    s = R.show(f"rules {kw}", tr); out.append(dict(cfg=f"rules {kw}", **s))
    blocks_of(tr, "rules")
    for k, v in list(learned.items())[:4] + list(learned.items())[-4:]:
        print("   ", k, v)
print("t", round(time.time() - t0))
# single learned-direction checks, each block: trend-quality momentum t30 (both tails)
for k, z in (("t30", 0.15), ("t30", 0.25), ("t15", 0.15), ("t60", 0.2)):
    v = T_ = R.T[k] if k in R.T else C.add_derived(R.T)[k]
    v = v.to_numpy()
    tr = C.simulate(R.T, np.where(v >= z, 1.0, -1.0), np.where(v <= -z, 1.0, -1.0), {b: 0 for b in C.BLOCKS})
    s = R.show(f"trend-quality momentum {k} >= {z}", tr); out.append(dict(cfg=f"tq {k} {z}", **s))
    tr = C.simulate(R.T, np.where(v <= -z, 1.0, -1.0), np.where(v >= z, 1.0, -1.0), {b: 0 for b in C.BLOCKS})
    s = R.show(f"trend-quality fade {k} >= {z}", tr); out.append(dict(cfg=f"tqfade {k} {z}", **s))
pd.DataFrame(out).to_csv(os.path.join(C.HERE, "cv_round2.csv"), index=False)
print("elapsed", round(time.time() - t0))
