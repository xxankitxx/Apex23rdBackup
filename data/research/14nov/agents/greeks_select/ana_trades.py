"""post-hoc slices of a sweep's saved FOUND trades: by time of day, sessions to expiry and side (found only)."""
import sys
import numpy as np, pandas as pd
p = sys.argv[1]; pat = sys.argv[2] if len(sys.argv) > 2 else ""
T = pd.read_parquet(p)
T = T[T.variant.str.contains(pat)] if pat else T
T["exp"] = T.dte == 0
T["tod"] = pd.cut(T.minute, [0, 45, 90, 150, 210, 270, 345])
pd.set_option("display.width", 250)
for v, x in T.groupby("variant"):
    print("\n==", v, len(x))
    g = x.groupby(["exp", "tod"]).ret.agg(["count", "mean", lambda r: (r > 0).mean()]).round(2)
    print(g.unstack(0).to_string())
    print(x.groupby(["exp", "dte"]).ret.agg(["count", "mean"]).round(2).T.to_string())
    print(x.groupby(["exp", "why"]).ret.agg(["count", "mean"]).round(2).T.to_string())
