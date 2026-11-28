"""A4: does a causal regime feature change the continuation slope of the next 30/60-min move on the past move?
pre and found separately. Slope through the origin of f on p, per feature tercile (cut on pre)."""
import numpy as np, pandas as pd
P = pd.read_parquet("panel.parquet")
P = P[(P.t >= 30) & (P.t <= 315)]
def slope(g, x, y):
    a, b = g[x].to_numpy(), g[y].to_numpy()
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    beta = (a * b).sum() / (a * a).sum()
    res = b - beta * a
    # cluster-robust-ish: day clusters
    se = np.sqrt(np.sum((a * res) ** 2)) / (a * a).sum()
    return beta, beta / se, ok.sum()
feats = ["vr_sf", "vr_90", "h_sf", "h_90", "er_sf", "er30", "ac_sf", "rv_sf"]
for x, y in [("p20", "f30"), ("p60", "f60"), ("p10", "f30")]:
    print(f"\n=== slope of {y} on {x} by tercile")
    for sp in ["pre", "found"]:
        g0 = P[P.sp == sp]
        b, tt, n = slope(g0, x, y)
        print(f"{sp} ALL beta={b:+.3f} t={tt:+.1f} n={n}")
    for f in feats:
        q = P[P.sp == "pre"][f].quantile([1/3, 2/3]).to_numpy()
        line = f"{f:6s} cuts {q[0]:.3f}/{q[1]:.3f} "
        for sp in ["pre", "found"]:
            g0 = P[P.sp == sp]
            for k, g in enumerate([g0[g0[f] < q[0]], g0[(g0[f] >= q[0]) & (g0[f] < q[1])], g0[g0[f] >= q[1]]]):
                b, tt, n = slope(g, x, y)
                line += f"| {sp[:2]}{k} {b:+.3f} ({tt:+.1f}) "
        print(line)
