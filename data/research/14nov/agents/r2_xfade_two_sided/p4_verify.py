"""check: the finalists' generators run through arena.run_day on 4 found sessions give exactly the trades of the found
replay built from isolated labels (so the found numbers of p2 / p2b are the harness's numbers)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
V = pd.read_parquet(os.path.join(HERE, "verify_found_trades.parquet"))
E = pd.read_parquet(os.path.join(HERE, "ev_found_iv.parquet")).set_index("eid")
L = pd.read_parquet(os.path.join(HERE, "lab_found.parquet"))
import xlib as XL
days = sorted(V.day.unique())
XN = E[(~E.exp) & E.xday & E.day.isin(days)]
trend = (XN.er3600 >= 0.14229383404002302) & (XN.R >= 0.8229099329440631)
want = {"xfade": [(XN.index, "fx0")], "xcb_rv": [(XN.index, "cbr")], "xfade_gauge": [(XN.index[~trend.to_numpy()], "fx0")]}
for g, parts in want.items():
    k = pd.concat([pd.DataFrame({"eid": ix, "lab": lb}) for ix, lb in parts])
    T = XL.account(k.merge(L, on=["eid", "lab"], how="inner"))
    a = T[["day", "i_in", "i_out", "ret"]].round(6).reset_index(drop=True) if len(T) else pd.DataFrame()
    b = V[V.gen == g][["day", "i_in", "i_out", "ret"]].round(6).sort_values(["day", "i_in"]).reset_index(drop=True)
    same = len(a) == len(b) and (a.values == b.values).all()
    print(g, "replay", len(a), "generator", len(b), "IDENTICAL" if same else "DIFFERENT")
    if not same:
        print(a.head(12)); print(b.head(12))
