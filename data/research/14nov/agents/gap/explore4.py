"""event study on 1-min bars: displacement from the prior close (gap + intraday) crossing Z em -> fade / follow.
also: the gap-fill touch (price comes back to the prior close after a gap of >= z em): bounce vs break."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, lab1s
m = lab1s.meta(); ks = sorted(m)
def sub(d):
    if d < "2023-11-14": return "pre1"
    if d < "2024-11-14": return "pre2"
    if "2026-05-07" <= d <= "2026-10-16": return "found"
    return None
ev = []
for j, d in enumerate(ks):
    s_ = sub(d)
    if j == 0 or s_ is None: continue
    D = m[d]; P = m[ks[j - 1]]
    if not D.get("em"): continue
    b = D["basis"]; o, h, l, c = (np.asarray(D[k], float) - b for k in "ohlc")
    pcs = P["c"][-1] - P["basis"]; em = D["em"]; g = (o[0] - pcs) / em
    disp = (c - pcs) / em
    for Z in (0.8, 1.1, 1.4):
        for sgn in (1, -1):
            w = np.flatnonzero(sgn * disp[:330] >= Z)
            if len(w):
                k = int(w[0]); e = c[k]
                r = dict(day=d, sub=s_, kind=f"disp{Z}", k=k, g=g, dte=D["dte"], gapside=np.sign(g) == sgn)
                for H in (30, 60, 120):
                    r[f"r{H}"] = -sgn * (c[min(k + H, 374)] - e) / em      # fade direction
                hh, ll = h[k + 1:k + 61].max(), l[k + 1:k + 61].min()
                r["mfe"] = (e - ll if sgn > 0 else hh - e) / em; r["mae"] = (hh - e if sgn > 0 else e - ll) / em
                ev.append(r)
    # gap-fill touch
    if abs(g) >= 0.3:
        sg = np.sign(g)
        w = np.flatnonzero((l <= pcs) if sg > 0 else (h >= pcs))
        if len(w) and w[0] >= 1 and w[0] < 330:
            k = int(w[0]); e = pcs
            r = dict(day=d, sub=s_, kind="filltouch", k=k, g=g, dte=D["dte"], gapside=True)
            for H in (30, 60, 120):
                r[f"r{H}"] = sg * (c[min(k + H, 374)] - e) / em          # bounce direction (back toward the gap)
            hh, ll = h[k + 1:k + 61].max(), l[k + 1:k + 61].min()
            r["mfe"] = (hh - e if sg > 0 else e - ll) / em; r["mae"] = (e - ll if sg > 0 else hh - e) / em
            ev.append(r)
E = pd.DataFrame(ev)
pd.set_option("display.width", 250)
def tstat(v): return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 else np.nan
g = E.groupby(["kind", "gapside", "sub"])
out = g.agg(n=("r60", "size"), k=("k", "median"), r30=("r30", "mean"), r60=("r60", "mean"), r120=("r120", "mean"),
            t60=("r60", tstat), t120=("r120", tstat), mfe=("mfe", "mean"), mae=("mae", "mean"))
print(out.round(2).to_string())
E.to_parquet("events1m.parquet")
