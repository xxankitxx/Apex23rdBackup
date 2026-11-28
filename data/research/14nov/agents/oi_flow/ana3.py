"""conditional maps: given a price move (the fade / momentum state), does the writers' flow separate what follows?
Mean default-ladder result of the CE and PE, per bucket, normal and expiry days, halves A (May-Jul) / B (Aug-Oct).
Counts are minutes (overlapping), days in brackets."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import sim

T = sim.table()
for c in ("cwd", "pwd", "mpd", "x_mom300", "x_mom900", "x_mom1200", "x_mom1800", "x_mom3600"):
    T[c + "_z"] = T[c] / T.em
T["half"] = np.where(T.day < "2026-08-01", "A", "B")


def show(g, by, title):
    print(f"\n-- {title}")
    t = g.groupby(by).agg(n=("y_CE", "size"), days=("day", "nunique"), CE=("y_CE", "mean"), PE=("y_PE", "mean"),
                          CEw=("y_CE", lambda x: (x > 0).mean() * 100), PEw=("y_PE", lambda x: (x > 0).mean() * 100))
    print(t.round(2).to_string())


for typ, g in (("normal", T[~T.exp]), ("expiry", T[T.exp])):
    print(f"\n=================== {typ}")
    mv = g.x_mom1200_z
    up = g[mv >= 0.4]; dn = g[mv <= -0.4]
    # writers' flow against the move: after a rally, call writing above (ca15>0) = writers lean against
    for nm, sub, f in (("rally 20m>=0.4em", up, "ca15"), ("rally 20m>=0.4em", up, "nf15"), ("rally", up, "cu15"), ("rally", up, "dpcr15"),
                       ("drop 20m<=-0.4em", dn, "pb15"), ("drop", dn, "nf15"), ("drop", dn, "pu15"), ("drop", dn, "dpcr15")):
        if len(sub) < 200:
            continue
        b = pd.qcut(sub[f].rank(method="first"), 4, labels=["q1", "q2", "q3", "q4"])
        show(sub.assign(b=b), ["b", "half"], f"{nm} by {f} quartile")
    # near the walls
    for nm, sub in (("within 0.15em above put wall", g[g.pwd_z.between(0, 0.15)]), ("within 0.15em below call wall", g[g.cwd_z.between(0, 0.15)])):
        b = pd.cut(sub.x_mom900_z, [-9, -0.3, -0.1, 0.1, 0.3, 9])
        show(sub.assign(b=b), ["b"], f"{nm}, by 15-min move (em)")
    b = pd.cut(g.mpd_z, [-9, -0.6, -0.3, -0.1, 0.1, 0.3, 0.6, 9])
    show(g.assign(b=b), ["b"], "F minus max pain (em)")
    b = pd.cut(g.pos, [-9, -0.5, -0.25, 0, 0.25, 0.5, 9])
    show(g.assign(b=b), ["b"], "position between put and call OI centroids")
