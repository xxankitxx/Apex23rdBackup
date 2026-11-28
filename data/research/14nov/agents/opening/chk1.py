import sys, numpy as np, pandas as pd
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import arena
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
pd.set_option("display.width", 250)
F = pd.read_parquet(f"{OUT}/x1_days.parquet")
for nm in ("qxf_k60_r0.9", "qxf_k60_r0.9_n3"):
    T = pd.read_parquet(f"{OUT}/tr_found_{nm}.parquet")
    T["mon"] = T.day.str[:7]
    dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r / 100) - 1))
    print(nm, "by month: trades, mean %, day_sum")
    print(pd.concat([T.groupby("mon").ret.agg(["size", "mean"]), dd.groupby(dd.index.str[:7]).sum().rename("day_sum")], axis=1).round(2).to_string())
    print(T.groupby("why").ret.agg(["size", "mean"]).round(2).to_string())
    T["hb"] = pd.cut(T.minute, [0, 90, 150, 210, 270, 345])
    print(T.groupby("hb").ret.agg(["size", "mean"]).round(2).to_string())
    print(T.groupby("side").ret.agg(["size", "mean"]).round(2).to_string())
    print(T.groupby("price").ret.agg(["size", "mean"]).round(2).to_string())
    print(T.groupby("dte").ret.agg(["size", "mean"]).round(2).to_string())
    G = T.merge(F, on="day")
    G["gb"] = pd.cut(G.gz.abs(), [0, 0.15, 0.35, 9]); G["pb"] = pd.qcut(G.prz, 3)
    print(G.groupby("gb").ret.agg(["size", "mean"]).round(2).to_string()); print(G.groupby("pb").ret.agg(["size", "mean"]).round(2).to_string())
    # top-5 day concentration
    print("top 5 days:", dd.sort_values(ascending=False).head(5).round(1).to_dict(), "sum without top 5:", round(dd.sort_values(ascending=False).iloc[5:].sum(), 1))
C = arena.champion_trades(); days = [d for d in arena.sessions("found") if not arena.is_expiry(d)]
C = C[C.day.isin(days)]
T = pd.read_parquet(f"{OUT}/tr_found_qxf_k60_r0.9.parquet")
P = arena.pool(C, T)
print("pooled: champion trades kept", int((P.tag != "qxf").sum()), "of", len(C), "; qxf kept", int((P.tag == "qxf").sum()), "of", len(T))
dropped = C.merge(P[["day", "i_in"]], on=["day", "i_in"], how="left", indicator=True)
print("champion trades displaced: n", int((dropped._merge == "left_only").sum()), "mean ret", round(dropped[dropped._merge == "left_only"].ret.mean(), 2), "kept mean", round(dropped[dropped._merge == "both"].ret.mean(), 2))
q = T.merge(P[["day", "i_in", "tag"]], on=["day", "i_in"], how="left", indicator=True)
print("qxf displaced:", int((q._merge == "left_only").sum()), "mean", round(q[q._merge == "left_only"].ret.mean(), 2), "kept mean", round(q[q._merge == "both"].ret.mean(), 2))
