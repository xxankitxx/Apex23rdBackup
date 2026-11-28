"""heavyweights / x2_ic: which heavyweight inputs say anything about the next minutes (found split only).
For each feature: rank correlation with the forward index move (labels, analysis only) per day type, the share of days
with the same sign, and the mean CE / PE outcome (ladder A, B, C) in the top / bottom deciles."""
import os, sys
import numpy as np, pandas as pd

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
print(G.shape, G.groupby("typ").day.nunique().to_dict())
F = ["hw_mv1", "hw_mv5", "hw_mv15", "hw_brd1", "hw_brd5", "hw_brd15", "hw_bank_x1", "hw_bank_x5", "hw_bank_x15", "hw_lead1", "hw_lead5", "hw_lead15",
     "zv30", "zv60", "cdiv", "cdz", "brd10", "brd30", "brd60", "zbx30", "zbx60", "zN15", "zN30", "zN60", "zH15", "zH30", "zH60"]
rows = []
for typ in ("N", "E"):
    g = G[G.typ == typ]
    for f in F:
        r = {"typ": typ, "f": f}
        for k in (10, 30):
            y = f"y_fwd{k}"
            ok = g[f].notna() & g[y].notna()
            r[f"ic{k}"] = round(g.loc[ok, f].rank().corr(g.loc[ok, y].rank()), 3)
            per = g[ok].groupby("day").apply(lambda d: d[f].rank().corr(d[y].rank()))
            r[f"pos{k}"] = round((per > 0).mean(), 2)
        q = g[f].rank(pct=True)
        for lad in ("A", "C"):
            r[f"hiCE_{lad}"] = round(g.loc[q >= 0.9, f"r_CE_{lad}"].mean(), 2)
            r[f"hiPE_{lad}"] = round(g.loc[q >= 0.9, f"r_PE_{lad}"].mean(), 2)
            r[f"loCE_{lad}"] = round(g.loc[q <= 0.1, f"r_CE_{lad}"].mean(), 2)
            r[f"loPE_{lad}"] = round(g.loc[q <= 0.1, f"r_PE_{lad}"].mean(), 2)
        rows.append(r)
R = pd.DataFrame(rows)
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 200):
    print(R.to_string(index=False))
    for typ in ("N", "E"):
        g = G[G.typ == typ]
        print(typ, "base CE_A", round(g.r_CE_A.mean(), 2), "PE_A", round(g.r_PE_A.mean(), 2), "CE_C", round(g.r_CE_C.mean(), 2), "PE_C", round(g.r_PE_C.mean(), 2))
