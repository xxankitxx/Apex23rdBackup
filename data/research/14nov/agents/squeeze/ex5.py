import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\squeeze")
import numpy as np, pandas as pd
import sim
pd.set_option("display.width", 250)
F = pd.read_parquet("events_fade_found.parquet")
F["xday"] = np.where(F.bside == "CE", F.dayhi, F.daylo)
S = F[(~F.exp) & (F.kind == "fbrk") & F.xday].copy()
T = sim.replay(S, "Q")
T = T.merge(S.drop_duplicates(["day", "i", "side"])[["day", "i", "side", "W", "zr", "zrv", "m", "dayrng", "vw" if "vw" in S else "f_vwap_d"]].assign(i_in=lambda d: d.i + 1), on=["day", "i_in", "side"], how="left")
def a(g): return pd.Series(dict(n=len(g), mean=g.ret.mean(), win=100 * (g.ret > 0).mean(), sum=g.ret.sum()))
T["hb"] = pd.cut(T.m_x, [0, 15, 30, 60, 120, 180, 240, 300, 400]); T["zb"] = pd.cut(T.zr, [0, 0.5, 0.7, 0.9, 1.2, 9])
T["drb"] = pd.qcut(T.dayrng, 4)
for c in ("hb", "W", "zb", "drb", "side"):
    print(T.groupby(c, observed=True).apply(a).round(2).T.to_string())
print(T.why.value_counts() if "why" in T else "")
# unique events (not account): xday events by W and zr
print(S.groupby(["W", pd.cut(S.zr, [0, 0.5, 0.7, 0.9, 1.2, 9])], observed=True).ret_Q.agg(["count", "mean"]).round(2).unstack().to_string())
