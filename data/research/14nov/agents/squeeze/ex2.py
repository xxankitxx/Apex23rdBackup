import numpy as np, pandas as pd
pd.set_option("display.width", 250)
E = pd.read_parquet("events_found.parquet").drop_duplicates(["day", "i", "side", "kind", "W"])
def agg(g, ex):
    r = g[f"ret_{ex}"].dropna(); dd = g.groupby("day")[f"ret_{ex}"].mean()
    return pd.Series(dict(n=len(r), mean=r.mean(), win=(r > 0).mean() * 100, t=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if len(dd) > 2 else np.nan))
Nn = E[~E.exp]; Ee = E[E.exp]
for nm, S, ex in (("normal", Nn, "N"), ("normal", Nn, "S"), ("expiry", Ee, "E")):
    S = S.copy()
    S["zb"] = pd.cut(S.zr, [0, 0.5, 0.7, 0.9, 1.1, 1.3, 9])
    S["zvb"] = pd.qcut(S.zrv, 5)
    S["hb"] = pd.cut(S.m, [0, 30, 60, 120, 180, 240, 300, 400])
    S["crb"] = pd.qcut(S.cr, 5)
    for k in ("brk", "ext", "fmid"):
        T = S[S.kind == k]
        print(f"\n### {nm} {ex} {k}")
        for col in ("zb", "zvb", "hb", "crb"):
            print(T.groupby(col, observed=True).apply(lambda g: agg(g, ex)).round(2).T.to_string())
