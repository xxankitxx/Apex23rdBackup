"""A5: stretch events (|p20| >= z20 or |p60| >= z60, first per 20 min per side) -> mean signed continuation of the next
30/60 min, by regime tercile; day-clustered t. pre and found."""
import numpy as np, pandas as pd
P = pd.read_parquet("panel.parquet")
P = P[(P.t >= 30) & (P.t <= 315)].copy()
def tstat(g, col):
    d = g.groupby("day")[col].sum()
    n = len(g)
    return g[col].mean(), (d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))) if len(d) > 2 else np.nan, n
feats = ["vr_sf", "vr_90", "h_sf", "h_90", "er_sf", "er30", "ac_sf", "rv_sf"]
for px, z, fy in [("p20", 0.3, "f30"), ("p20", 0.3, "f60"), ("p60", 0.5, "f60"), ("p10", 0.2, "f30")]:
    E = P[np.abs(P[px]) >= z].copy()
    E["y"] = np.sign(E[px]) * E[fy]
    # thin: first per day per side per 20 min
    E["sd"] = np.sign(E[px]); E = E.sort_values(["day", "sd", "t"])
    keep = []; last = {}
    for r in E.itertuples():
        k = (r.day, r.sd)
        if k not in last or r.t - last[k] >= 20:
            keep.append(r.Index); last[k] = r.t
    E = E.loc[keep]
    print(f"\n=== {px}>={z} -> {fy} (positive = continuation)")
    for sp in ["pre", "found"]:
        mu, tt, n = tstat(E[E.sp == sp], "y")
        print(f"  {sp} ALL mean={mu:+.3f} t={tt:+.1f} n={n}")
    for f in feats:
        q = P[P.sp == "pre"][f].quantile([1/3, 2/3]).to_numpy()
        line = f"  {f:6s} "
        for sp in ["pre", "found"]:
            g0 = E[E.sp == sp]
            for k, g in enumerate([g0[g0[f] < q[0]], g0[(g0[f] >= q[0]) & (g0[f] < q[1])], g0[g0[f] >= q[1]]]):
                mu, tt, n = tstat(g, "y")
                line += f"| {sp[:2]}{k} {mu:+.3f} ({tt:+.1f},{n}) "
        print(line)
