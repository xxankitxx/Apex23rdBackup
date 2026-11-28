"""heavyweights / x6_raw: does the 1-minute lead survive the fill? Forward moves of the RAW future from the fill second
(i + 1) by decile of the lead, and the fixed-hold option outcomes (analysis only, found split)."""
import os
import numpy as np, pandas as pd

HERE = r"D:\ApexOptions\data\research\14nov\agents\heavyweights"
G = pd.read_parquet(os.path.join(HERE, "x1_found.parquet"))
T = pd.read_parquet(os.path.join(HERE, "x4_tab_found.parquet"))
F = T[(T.side == "CE") & (T.lad == "H10")][["day", "minute", "f0", "f5", "f10", "f20"]]
W = T.pivot_table(index=["day", "minute"], columns=["side", "lad"], values="ret")
W.columns = [f"q_{s}_{l}" for s, l in W.columns]
X = G.merge(F, on=["day", "minute"]).merge(W.reset_index(), on=["day", "minute"])
X["m5"] = X.f5 - X.f0; X["m10"] = X.f10 - X.f0; X["m20"] = X.f20 - X.f0
X["z1"] = X.hw_lead1 / X.em; X["z5"] = X.hw_lead5 / X.em
for typ in ("N", "E"):
    x = X[X.typ == typ]
    for f in ("z1", "z5", "cdz"):
        q = pd.qcut(x[f].rank(method="first"), 10, labels=False)
        t = x.groupby(q).agg(v=(f, "mean"), m5=("m5", "mean"), m10=("m10", "mean"), m20=("m20", "mean"), fs10=("y_fwd10", "mean"),
                             ce5=("q_CE_H5", "mean"), pe5=("q_PE_H5", "mean"), ce10=("q_CE_H10", "mean"), pe10=("q_PE_H10", "mean"),
                             ce20=("q_CE_H20", "mean"), pe20=("q_PE_H20", "mean"), ces=("q_CE_S20", "mean"), pes=("q_PE_S20", "mean"))
        print(typ, f); print(t.round(3).T.to_string())
    print(typ, "base", x[[c for c in X.columns if c.startswith("q_")]].mean().round(2).to_dict())
