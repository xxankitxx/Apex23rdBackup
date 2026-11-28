import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
E = pd.read_parquet(os.path.join(HERE, "events_found.parquet"))
pd.set_option("display.width", 250)
def tstat(g, col="r1800"):
    d = g.groupby("day")[col].mean()
    return d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
def summ(Z, by):
    out = []
    for k, g in Z.groupby(by):
        out.append(dict(zip(by if isinstance(by, list) else [by], k if isinstance(k, tuple) else [k]), n=len(g), days=g.day.nunique(),
                        r900=g.r900.mean(), r1800=g.r1800.mean(), r3600=g.r3600.mean(), mae=g.mae.mean(), win=g.win.mean(), t1800=tstat(g), t3600=tstat(g, "r3600")))
    return pd.DataFrame(out).round(2)
N = E[~E.expd].copy()
N["fade"] = N.kind.isin(["REJ", "FAIL"])
N["st60"] = pd.cut(N.mv60, [-9, 0, 0.3, 0.6, 9])
N["st20"] = pd.cut(N.mv20, [-9, 0, 0.2, 0.4, 9])
N["tod"] = pd.cut(N.e // 60, [0, 45, 105, 180, 270, 400])
N["first"] = N.k == 1
N["lv2"] = np.where(N.lvl.isin(["pdh", "pdl", "p5h", "p5l"]), "pdx", N.lvl)
print("side over all normal events:"); print(summ(N, ["kind", "side"]).to_string())
print(summ(N, ["kind", "st60"]).to_string())
print(summ(N, ["kind", "st20"]).to_string())
print(summ(N, ["kind", "tod"]).to_string())
print(summ(N, ["kind", "first"]).to_string())
print(summ(N, ["kind", "lv2", "first"]).to_string())
