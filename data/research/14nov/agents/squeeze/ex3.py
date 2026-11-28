import numpy as np, pandas as pd
pd.set_option("display.width", 250)
E = pd.read_parquet("events_found.parquet").drop_duplicates(["day", "i", "side", "kind", "W"])
def agg(g, ex):
    r = g[f"ret_{ex}"].dropna(); dd = g.groupby("day")[f"ret_{ex}"].mean()
    return pd.Series(dict(n=len(r), mean=r.mean(), win=(r > 0).mean() * 100, t=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if len(dd) > 2 else np.nan))
E["sg"] = np.where(E.side == "CE", 1, -1)
E["al60"] = E.sg * E.tr60      # trend alignment of the trade
E["xday"] = np.where(E.bside == "CE", E.dayhi, E.daylo)
E["vw"] = E.sg * E.f_vwap_d / E.em
for nm, S, ex in (("normal", E[~E.exp], "N"), ("expiry", E[E.exp], "E")):
    S = S.copy()
    for k in ("brk", "ext"):
        T = S[S.kind == k].copy()
        print(f"\n### {nm} {ex} {k}  M rows {T.o_iv.notna().sum()}")
        T["ivr"] = pd.qcut(T.o_iv_rich, 5, duplicates="drop"); T["iv15"] = pd.qcut(T.o_iv15, 5, duplicates="drop")
        T["vp"] = pd.qcut(T.o_vol_pace, 5, duplicates="drop"); T["al"] = pd.qcut(T.al60, 5); T["vwq"] = pd.qcut(T.vw, 5)
        T["dr"] = pd.qcut(T.dayrng, 5)
        for col in ("ivr", "iv15", "vp", "al", "xday", "vwq", "dr"):
            print(T.groupby(col, observed=True).apply(lambda g: agg(g, ex)).round(2).T.to_string())
