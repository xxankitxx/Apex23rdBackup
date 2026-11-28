"""heavyweights / x8_bias: is real-IV pricing at the minute boundary biased by the last minute's future move?
If the option's 1-minute close is stale against the future's close-of-minute second, the IV solved at that minute is
pushed up for the side the future just moved against, and the entry one second later inherits it. Compare the fixed
5-minute option result with what the underlying move alone would give (delta x raw move / premium), by decile of the
future's own last-minute move (found split, normal days; analysis only)."""
import os
import numpy as np, pandas as pd

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))[["day", "minute", "typ", "f_mom1", "hw_lead1", "em"]]
T = pd.read_parquet(os.path.join(HERE, "x4_tab_found.parquet"))
T = T[T.lad.isin(["H5", "H10"])]
X = T.merge(G, on=["day", "minute", "typ"])
X["mv5"] = (X.f5 - X.f0) * np.where(X.side == "CE", 1, -1)
X["mv10"] = (X.f10 - X.f0) * np.where(X.side == "CE", 1, -1)
for typ in ("N", "E"):
    x = X[(X.typ == typ)]
    x = x.assign(q=pd.qcut(x.f_mom1.rank(method="first"), 10, labels=False))
    t = x.pivot_table(index="q", columns=["lad", "side"], values="ret", aggfunc="mean").round(2)
    u = x[x.lad == "H5"].pivot_table(index="q", columns="side", values="mv5", aggfunc="mean").round(2)
    u.columns = [f"mv5_{c}" for c in u.columns]
    print(typ, "by decile of f_mom1 (future's own last-minute move)")
    print(pd.concat([x.groupby("q").f_mom1.mean().round(1), t, u], axis=1).to_string())
    # the slope of the 5-min option result on the 5-min underlying move, then the part not explained by it
    for side in ("CE", "PE"):
        y = x[(x.lad == "H5") & (x.side == side)]
        b = np.polyfit(y.mv5, y.ret, 1)
        y = y.assign(res=y.ret - np.polyval(b, y.mv5))
        print(typ, side, "slope %/pt", round(b[0], 3), "residual by decile:", y.groupby("q").res.mean().round(2).tolist())
