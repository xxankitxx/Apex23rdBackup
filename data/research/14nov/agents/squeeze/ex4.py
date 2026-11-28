import numpy as np, pandas as pd
pd.set_option("display.width", 250)
F = pd.read_parquet("events_fade_found.parquet").drop_duplicates(["day", "i", "side", "kind", "W"])
def agg(g, ex):
    r = g[f"ret_{ex}"].dropna(); dd = g.groupby("day")[f"ret_{ex}"].mean()
    return pd.Series(dict(n=len(r), mean=r.mean(), win=(r > 0).mean() * 100, t=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if len(dd) > 2 else np.nan))
F["bsg"] = np.where(F.bside == "CE", 1, -1)
F["xday"] = np.where(F.bside == "CE", F.dayhi, F.daylo)
F["vwb"] = F.bsg * F.f_vwap_d / F.em          # how far the BREAK is from VWAP, in its own direction
F["alb"] = F.bsg * F.tr60                     # the break's alignment with the 60-min move
F["op"] = F.bsg * F.fopen
for nm, S, exs in (("normal", F[~F.exp], ("N", "W", "S", "Q")), ("expiry", F[F.exp], ("E", "EW"))):
    for ex in exs:
        print(f"\n######## {nm} exit {ex}")
        print(S.groupby(["kind", "W"]).apply(lambda g: agg(g, ex)).round(2).to_string())
    ex = exs[0] if nm == "expiry" else "W"
    for k in ("fbrk", "fext"):
        T = S[S.kind == k].copy()
        print(f"\n### {nm} {ex} {k}")
        T["zb"] = pd.cut(T.zr, [0, 0.5, 0.7, 0.9, 1.1, 1.3, 9]); T["hb"] = pd.cut(T.m, [0, 30, 60, 120, 180, 240, 300, 400])
        T["vwq"] = pd.qcut(T.vwb, 5); T["al"] = pd.qcut(T.alb, 5); T["opq"] = pd.qcut(T.op, 5); T["dr"] = pd.qcut(T.dayrng, 5)
        T["zvb"] = pd.qcut(T.zrv, 5)
        for col in ("xday", "zb", "zvb", "hb", "vwq", "al", "opq", "dr"):
            print(T.groupby(col, observed=True).apply(lambda g: agg(g, ex)).round(2).T.to_string())
