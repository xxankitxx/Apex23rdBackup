import os, numpy as np, pandas as pd
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
T = pd.read_parquet(os.path.join(OUT, "x1_trades.parquet")); F = pd.read_parquet(os.path.join(OUT, "x1_days.parquet"))
T = T.merge(F, on=["day", "typ"], how="left")
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
def agg(g):
    r = g.ret
    return pd.Series(dict(n=len(r), mean=round(r.mean(), 2), win=round(100 * (r > 0).mean()), t=round(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))), 2) if len(r) > 2 else np.nan))
S = T[(T.typ == "normal") & T.ev.str.startswith("orb") & (T.exitv == "base") & (T.rule == "fade")].copy()
S["m"] = S.i // 60
S["mbin"] = pd.cut(S.m, [0, 20, 30, 45, 60, 90, 150, 260], right=False)
S["kind"] = S.ev.str.split("_").str[1]
print(S.groupby(["kind", "mbin"]).apply(agg).to_string())
print(S.groupby(["ev", "mbin"]).apply(agg).to_string())
# extension of the break in em units
S["xz"] = S.ext / S.em
S["xbin"] = pd.cut(S.xz, [0, 0.02, 0.05, 0.1, 9])
print(S.groupby(["kind", "xbin"]).apply(agg).to_string())
# by dte
print(S[S.ev.isin(["orb30_b1", "orb60_b1"])].groupby(["ev", "dte"]).apply(agg).to_string())
# by month
S["mon"] = S.day.str[:7]
print(S[S.ev.isin(["orb30_b1", "orb60_b1", "orb10_b2", "orb5_b2", "orb15_b2"])].groupby(["mon", "ev"]).ret.mean().unstack().round(1).to_string())
