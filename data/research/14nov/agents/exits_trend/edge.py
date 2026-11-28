"""edge curve of trend entries on the FOUND split only: signed forward move (points, and in units of the 15-min
implied move em15) at horizons after the entry second. No pricing; tells which hold / stop profile could work."""
import sys, time, os
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import numpy as np, pandas as pd
import arena, fam, lab1s
H = [60, 120, 300, 600, 900, 1200, 1800, 2700, 3600, 5400]
T_FLAT = 365 * 60
def ents(D, X):
    if D["dte0"]:
        return {"exp": lab1s.sig_exp(D, X)}
    return {"pb": fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0),
            "brk1200": fam.sig_brk(D, X, W=1200, vmin=40.0, gap=900),
            "brk600": fam.sig_brk(D, X, W=600, vmin=30.0, gap=900),
            "dayx": fam.sig_dayx(D, X),
            "flag": fam.sig_flag(D, X)}
rows = []
t0 = time.time()
days = arena.sessions("found")
for n, d in enumerate(days):
    typ = "expiry" if arena.is_expiry(d) else "normal"
    if typ == "expiry" and not arena.has_wx(d):
        continue
    ctx = arena.context(d)
    if ctx is None:
        continue
    D, X = ctx["D"], ctx["X"]
    fs = D["fs"]
    for k, sig in ents(D, X).items():
        for (i, side, tag) in sig:
            if i < 60 or i > 345 * 60:
                continue
            sg = 1 if side == "CE" else -1
            em = X["em15"][i]
            r = dict(day=d, typ=typ, ent=k, i=i, side=side, em=em, dte=D["dte"])
            for h in H:
                j = min(i + 1 + h, T_FLAT, arena.N - 1)
                r[f"h{h}"] = sg * (fs[j] - fs[i + 1])
            seg = sg * (fs[i + 1:min(i + 1 + 5400, T_FLAT)] - fs[i + 1])
            r["mfe"] = float(np.nanmax(seg)) if len(seg) else np.nan
            r["mae"] = float(np.nanmin(seg)) if len(seg) else np.nan
            r["mom3600"] = sg * X["mom3600"][i]; r["er1200"] = X["er1200"][i]; r["rng3600"] = X["rng3600"][i]
            rows.append(r)
    if n % 20 == 0:
        print(n, d, round(time.time() - t0, 1), flush=True)
E = pd.DataFrame(rows)
E.to_parquet("edge_found.parquet")
pd.set_option("display.width", 250)
g = E.groupby("ent")
print(g.size())
print(g[[f"h{h}" for h in H]].mean().round(1))
print((E[[f"h{h}" for h in H]].div(E.em, axis=0)).groupby(E.ent).mean().round(3))
print(g[[f"h{h}" for h in H]].apply(lambda x: (x > 0).mean()).round(2))
print(g[["mfe", "mae"]].median().round(1))
print("time", round(time.time() - t0, 1))
