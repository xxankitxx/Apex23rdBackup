"""descriptive pass over the found-split event table (single events, before the account logic)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd

E = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\squeeze\events_found.parquet")
E = E.drop_duplicates(["day", "i", "side", "kind", "W"])
print(len(E), E.day.nunique(), E.exp.sum())
pd.set_option("display.width", 250)


def agg(g, ex):
    r = g[f"ret_{ex}"].dropna()
    dd = g.groupby("day")[f"ret_{ex}"].mean()
    return pd.Series(dict(n=len(r), mean=r.mean(), win=(r > 0).mean() * 100, med=r.median(),
                          t=dd.mean() / (dd.std(ddof=1) / np.sqrt(len(dd))) if len(dd) > 2 else np.nan))


for typ, exs in ((False, ("N", "Q", "W", "S")), (True, ("E", "EW", "EQ"))):
    S = E[E.exp == typ]
    print("\n==== expiry" if typ else "\n==== normal", len(S))
    for ex in exs:
        print("-- exit", ex)
        print(S.groupby(["kind", "W"]).apply(lambda g: agg(g, ex)).round(2).to_string())
