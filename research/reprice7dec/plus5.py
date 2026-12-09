"""7 Dec, owner: "find out when the price reached +5 % first what was the win rate". From grid.parquet: cases where the
bid touched +5 % of the price paid before -5 % (and the reverse), and what followed: +10 % before -10 %, +15 %, and the
bid at 30 minutes. Events use the panel bar; cases = first minute per day and side after 10 minutes without one."""
import os, numpy as np, pandas as pd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
R = pd.read_parquet(os.path.join(OUT, "grid.parquet"))
R = R[(R.src == "base") | (R.extra >= np.maximum(1.5, 0.015 * R.p1))]
def eps(d):
    h = d.sort_values(["day", "m", "extra"], ascending=[True, True, False]).drop_duplicates(["day", "m"])
    prev = h.groupby("day").m.shift(1)
    return h[prev.isna() | (h.m - prev > 10)]
L = []
def block(nm, d):
    n = len(d)
    if not n: return
    up, dn = d[d.u5 < d.d5], d[d.d5 < d.u5]; no = n - len(up) - len(dn)
    L.append(f"{nm}: {n} cases; +5 % came first in {len(up)} ({100*len(up)/n:.1f}%), -5 % first in {len(dn)} ({100*len(dn)/n:.1f}%), neither {no}")
    for lab, x in (("after +5 % first", up), ("after -5 % first", dn)):
        if len(x):
            L.append(f"    {lab}: went on to +10 % before -10 % in {100*(x.u10 < x.d10).mean():5.1f}%, to -10 % first in {100*(x.d10 < x.u10).mean():5.1f}%, "
                     f"reached +15 % at some point {100*(x.u15 < 10**9).mean():5.1f}%, came back to the price paid or lower by 30 min {100*(x.ret30 <= 0).mean():5.1f}%, average at 30 min {x.ret30.mean():+5.1f}%")
    L.append(f"    overall: +10 % before -10 % in {100*(d.u10 < d.d10).mean():.1f}%, -10 % first in {100*(d.d10 < d.u10).mean():.1f}%")
for side, sn in (("CE", "calls"), ("PE", "puts")):
    for dn_, sel in (("all days", R.dte >= 0), ("not expiry day", R.dte >= 1)):
        L.append(f"\n===== {sn}, {dn_} =====")
        X = R[(R.side == side) & sel]
        block("sat still (within 12)", eps(X[X.src == "sat"]))
        block("very still (within 6)", eps(X[(X.src == "sat") & (X.rng < 6)]))
        block("came back (12+ away)", eps(X[X.src == "away"]))
        block("no reason (every 5th minute, both strikes)", X[X.src == "base"])
txt = "\n".join(L); open(os.path.join(OUT, "plus5.txt"), "w", encoding="utf-8").write(txt); print(txt)
